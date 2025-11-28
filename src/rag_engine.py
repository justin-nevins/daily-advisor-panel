"""
RAG Engine for Daily Advisor Panel.
Handles embedding generation, storage, and retrieval using Chroma.
"""

import json
from pathlib import Path
from typing import Optional
import chromadb
from chromadb.utils import embedding_functions
from openai import OpenAI

from .config import config, ADVISORS_DIR, CHROMA_DIR


class RAGEngine:
    """Retrieval-Augmented Generation engine using Chroma and OpenAI embeddings."""

    def __init__(self):
        self.client = OpenAI(api_key=config.openai.api_key)

        # Initialize Chroma with persistent storage
        CHROMA_DIR.mkdir(parents=True, exist_ok=True)
        self.chroma_client = chromadb.PersistentClient(path=str(CHROMA_DIR))

        # Use OpenAI embeddings
        self.embedding_fn = embedding_functions.OpenAIEmbeddingFunction(
            api_key=config.openai.api_key,
            model_name=config.openai.embedding_model
        )

    def get_or_create_collection(self, advisor_id: str) -> chromadb.Collection:
        """Get or create a collection for an advisor."""
        return self.chroma_client.get_or_create_collection(
            name=f"advisor_{advisor_id}",
            embedding_function=self.embedding_fn,
            metadata={"advisor": advisor_id}
        )

    def index_advisor_content(self, advisor_id: str, advisor_path: Path) -> int:
        """Index all RAG content for an advisor."""
        collection = self.get_or_create_collection(advisor_id)

        documents = []
        metadatas = []
        ids = []

        # Index quotes if exists
        quotes_path = advisor_path / "rag" / "quotes.json"
        if quotes_path.exists():
            with open(quotes_path, "r", encoding="utf-8") as f:
                quotes_data = json.load(f)

            for quote in quotes_data.get("quotes", []):
                doc_id = f"{advisor_id}_quote_{quote['id']}"
                documents.append(
                    f"Quote: {quote['text']}\nContext: {quote.get('context', '')}\nSource: {quote.get('source', '')}"
                )
                metadatas.append({
                    "type": "quote",
                    "source": quote.get("source", ""),
                    "topics": ",".join(quote.get("topics", []))
                })
                ids.append(doc_id)

        # Index frameworks if exists
        frameworks_path = advisor_path / "rag" / "frameworks.md"
        if frameworks_path.exists():
            content = frameworks_path.read_text(encoding="utf-8")
            chunks = self._chunk_markdown(content, advisor_id, "framework")
            for i, (chunk, meta) in enumerate(chunks):
                documents.append(chunk)
                metadatas.append(meta)
                ids.append(f"{advisor_id}_framework_{i}")

        # Index articles if exists
        articles_dir = advisor_path / "rag" / "articles"
        if articles_dir.exists():
            for article_path in articles_dir.glob("*.md"):
                content = article_path.read_text(encoding="utf-8")
                chunks = self._chunk_markdown(
                    content, advisor_id, "article", article_path.stem
                )
                for i, (chunk, meta) in enumerate(chunks):
                    documents.append(chunk)
                    metadatas.append(meta)
                    ids.append(f"{advisor_id}_article_{article_path.stem}_{i}")

        # Index examples if exists
        examples_path = advisor_path / "examples.md"
        if examples_path.exists():
            content = examples_path.read_text(encoding="utf-8")
            chunks = self._chunk_markdown(content, advisor_id, "example")
            for i, (chunk, meta) in enumerate(chunks):
                documents.append(chunk)
                metadatas.append(meta)
                ids.append(f"{advisor_id}_example_{i}")

        # Add to collection (skip if empty)
        if documents:
            # Upsert to handle re-indexing
            collection.upsert(
                documents=documents,
                metadatas=metadatas,
                ids=ids
            )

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

        return chunks

    def retrieve(
        self,
        advisor_id: str,
        query: str,
        top_k: Optional[int] = None
    ) -> list[dict]:
        """Retrieve relevant documents for a query."""
        top_k = top_k or config.top_k_results

        try:
            collection = self.chroma_client.get_collection(
                name=f"advisor_{advisor_id}",
                embedding_function=self.embedding_fn
            )
        except ValueError:
            # Collection doesn't exist
            return []

        results = collection.query(
            query_texts=[query],
            n_results=top_k
        )

        # Format results
        documents = []
        if results["documents"] and results["documents"][0]:
            for i, doc in enumerate(results["documents"][0]):
                documents.append({
                    "content": doc,
                    "metadata": results["metadatas"][0][i] if results["metadatas"] else {},
                    "distance": results["distances"][0][i] if results["distances"] else 0
                })

        return documents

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
