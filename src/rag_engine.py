from __future__ import annotations
"""
RAG Engine for Daily Advisor Panel.
Handles embedding generation, storage, and retrieval using OpenAI + NumPy.
(Python 3.14 compatible - no chromadb dependency)
"""

import json
from pathlib import Path
from typing import Optional
import numpy as np
from openai import OpenAI

from .config import config, ADVISORS_DIR, CHROMA_DIR


class RAGEngine:
    """Retrieval-Augmented Generation engine using OpenAI embeddings and NumPy similarity."""

    def __init__(self):
        self.client = OpenAI(api_key=config.openai.api_key)
        self.embeddings_dir = CHROMA_DIR  # Reuse the same directory
        self.embeddings_dir.mkdir(parents=True, exist_ok=True)

    def _get_embedding(self, text: str) -> list[float]:
        """Get embedding for a text using OpenAI."""
        response = self.client.embeddings.create(
            model=config.openai.embedding_model,
            input=text
        )
        return response.data[0].embedding

    def _get_embeddings_batch(self, texts: list[str]) -> list[list[float]]:
        """Get embeddings for multiple texts in batches."""
        embeddings = []
        batch_size = 100  # OpenAI allows up to 2048 inputs per request

        # Filter out empty texts and track indices
        valid_texts = [(i, t.strip()) for i, t in enumerate(texts) if t.strip()]

        if not valid_texts:
            return [[] for _ in texts]

        # Get embeddings for valid texts
        valid_embeddings = []
        for i in range(0, len(valid_texts), batch_size):
            batch = [t for _, t in valid_texts[i:i + batch_size]]
            response = self.client.embeddings.create(
                model=config.openai.embedding_model,
                input=batch
            )
            valid_embeddings.extend([item.embedding for item in response.data])

        # Map back to original indices
        result = [[] for _ in texts]
        for idx, (orig_idx, _) in enumerate(valid_texts):
            result[orig_idx] = valid_embeddings[idx]

        return result

    def _cosine_similarity(self, a: np.ndarray, b: np.ndarray) -> float:
        """Compute cosine similarity between two vectors."""
        return float(np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b)))

    def _load_index(self, advisor_id: str) -> Optional[dict]:
        """Load advisor index from disk."""
        index_path = self.embeddings_dir / f"{advisor_id}_index.json"
        if index_path.exists():
            with open(index_path, "r", encoding="utf-8") as f:
                return json.load(f)
        return None

    def _save_index(self, advisor_id: str, index: dict):
        """Save advisor index to disk."""
        index_path = self.embeddings_dir / f"{advisor_id}_index.json"
        with open(index_path, "w", encoding="utf-8") as f:
            json.dump(index, f, ensure_ascii=False, indent=2)

    def index_advisor_content(self, advisor_id: str, advisor_path: Path) -> int:
        """Index all RAG content for an advisor."""
        documents = []
        metadatas = []

        # Index quotes if exists
        quotes_path = advisor_path / "rag" / "quotes.json"
        if quotes_path.exists():
            with open(quotes_path, "r", encoding="utf-8") as f:
                quotes_data = json.load(f)

            for quote in quotes_data.get("quotes", []):
                documents.append(
                    f"Quote: {quote['text']}\nContext: {quote.get('context', '')}\nSource: {quote.get('source', '')}"
                )
                metadatas.append({
                    "type": "quote",
                    "source": quote.get("source", ""),
                    "topics": ",".join(quote.get("topics", []))
                })

        # Index frameworks if exists
        frameworks_path = advisor_path / "rag" / "frameworks.md"
        if frameworks_path.exists():
            content = frameworks_path.read_text(encoding="utf-8")
            chunks = self._chunk_markdown(content, advisor_id, "framework")
            for chunk, meta in chunks:
                documents.append(chunk)
                metadatas.append(meta)

        # Index articles if exists
        articles_dir = advisor_path / "rag" / "articles"
        if articles_dir.exists():
            for article_path in articles_dir.glob("*.md"):
                content = article_path.read_text(encoding="utf-8")
                chunks = self._chunk_markdown(
                    content, advisor_id, "article", article_path.stem
                )
                for chunk, meta in chunks:
                    documents.append(chunk)
                    metadatas.append(meta)

        # Index examples if exists
        examples_path = advisor_path / "examples.md"
        if examples_path.exists():
            content = examples_path.read_text(encoding="utf-8")
            chunks = self._chunk_markdown(content, advisor_id, "example")
            for chunk, meta in chunks:
                documents.append(chunk)
                metadatas.append(meta)

        # Generate embeddings and save index
        if documents:
            print(f"  Generating embeddings for {len(documents)} documents...")
            embeddings = self._get_embeddings_batch(documents)

            index = {
                "documents": documents,
                "metadatas": metadatas,
                "embeddings": embeddings
            }
            self._save_index(advisor_id, index)

        return len(documents)

    def _chunk_markdown(
        self,
        content: str,
        advisor_id: str,
        doc_type: str,
        source: str = ""
    ) -> list[tuple[str, dict]]:
        """Split markdown content into chunks."""
        chunks = []
        current_chunk = []
        current_length = 0

        for line in content.split("\n"):
            line_length = len(line)

            if current_length + line_length > config.chunk_size:
                if current_chunk:
                    chunk_text = "\n".join(current_chunk)
                    chunks.append((
                        chunk_text,
                        {"type": doc_type, "source": source, "advisor": advisor_id}
                    ))
                current_chunk = [line]
                current_length = line_length
            else:
                current_chunk.append(line)
                current_length += line_length

        # Add final chunk
        if current_chunk:
            chunk_text = "\n".join(current_chunk)
            chunks.append((
                chunk_text,
                {"type": doc_type, "source": source, "advisor": advisor_id}
            ))

        # Filter out empty chunks
        return [(text, meta) for text, meta in chunks if text.strip()]

    def retrieve(
        self,
        advisor_id: str,
        query: str,
        top_k: Optional[int] = None
    ) -> list[dict]:
        """Retrieve relevant documents for a query."""
        top_k = top_k or config.top_k_results

        index = self._load_index(advisor_id)
        if not index or not index.get("documents"):
            return []

        # Get query embedding
        query_embedding = np.array(self._get_embedding(query))

        # Calculate similarities
        similarities = []
        for i, doc_embedding in enumerate(index["embeddings"]):
            sim = self._cosine_similarity(query_embedding, np.array(doc_embedding))
            similarities.append((i, sim))

        # Sort by similarity (highest first)
        similarities.sort(key=lambda x: x[1], reverse=True)

        # Return top k results
        results = []
        for i, sim in similarities[:top_k]:
            results.append({
                "content": index["documents"][i],
                "metadata": index["metadatas"][i],
                "distance": 1 - sim  # Convert similarity to distance for consistency
            })

        return results

    def index_all_advisors(self) -> dict[str, int]:
        """Index all advisors' RAG content."""
        results = {}

        # Council advisors
        council_dir = ADVISORS_DIR / "council"
        if council_dir.exists():
            for advisor_path in council_dir.iterdir():
                if advisor_path.is_dir():
                    count = self.index_advisor_content(advisor_path.name, advisor_path)
                    results[advisor_path.name] = count

        # Domain experts
        experts_dir = ADVISORS_DIR / "domain-experts"
        if experts_dir.exists():
            for advisor_path in experts_dir.iterdir():
                if advisor_path.is_dir():
                    count = self.index_advisor_content(advisor_path.name, advisor_path)
                    results[advisor_path.name] = count

        return results


# Singleton instance
_rag_engine: Optional[RAGEngine] = None


def get_rag_engine() -> RAGEngine:
    """Get the singleton RAG engine instance."""
    global _rag_engine
    if _rag_engine is None:
        _rag_engine = RAGEngine()
    return _rag_engine
