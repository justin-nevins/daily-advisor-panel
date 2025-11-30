from __future__ import annotations
"""
Advisor management module.
Loads advisor prompts and manages advisor metadata.
"""

from pathlib import Path
from typing import Optional
from pydantic import BaseModel

from .config import COUNCIL_DIR, DOMAIN_EXPERTS_DIR


class AdvisorInfo(BaseModel):
    """Information about an advisor."""
    id: str
    name: str
    archetype: str
    philosophy: str
    system_prompt: str
    expertise_areas: list[str]
    keywords: list[str]
    path: Path

    class Config:
        arbitrary_types_allowed = True


def parse_prompt_md(content: str) -> dict:
    """Parse a prompt.md file and extract structured data."""
    data = {
        "name": "",
        "archetype": "",
        "philosophy": "",
        "system_prompt": "",
        "expertise_areas": [],
        "keywords": []
    }

    lines = content.split("\n")
    current_section = None
    system_prompt_lines = []
    in_system_prompt = False

    for line in lines:
        stripped = line.strip()

        # Extract name
        if stripped.startswith("**Name:**"):
            data["name"] = stripped.replace("**Name:**", "").strip()

        # Extract archetype
        elif stripped.startswith("**Archetype:**"):
            data["archetype"] = stripped.replace("**Archetype:**", "").strip()

        # Extract philosophy
        elif stripped.startswith("**Philosophy:**"):
            data["philosophy"] = stripped.replace("**Philosophy:**", "").strip()

        # Track sections
        elif stripped.startswith("## "):
            section_name = stripped[3:].lower()
            if "system prompt" in section_name:
                in_system_prompt = True
                current_section = "system_prompt"
            elif "expertise" in section_name:
                in_system_prompt = False
                current_section = "expertise"
            elif "routing" in section_name or "trigger" in section_name:
                in_system_prompt = False
                current_section = "routing"
            else:
                in_system_prompt = False
                current_section = None

        # Collect system prompt (blockquote lines)
        elif in_system_prompt and stripped.startswith(">"):
            system_prompt_lines.append(stripped[1:].strip())

        # Collect expertise areas
        elif current_section == "expertise" and stripped.startswith("- "):
            data["expertise_areas"].append(stripped[2:])

        # Extract keywords
        elif stripped.startswith("**Keywords:**"):
            keywords_str = stripped.replace("**Keywords:**", "").strip()
            data["keywords"] = [k.strip() for k in keywords_str.split(",")]

    # Join system prompt
    data["system_prompt"] = "\n".join(system_prompt_lines)

    return data


def load_advisor(advisor_id: str, advisor_type: str = "council") -> Optional[AdvisorInfo]:
    """Load an advisor by ID."""
    if advisor_type == "council":
        base_dir = COUNCIL_DIR
    else:
        base_dir = DOMAIN_EXPERTS_DIR

    advisor_path = base_dir / advisor_id
    prompt_path = advisor_path / "prompt.md"

    if not prompt_path.exists():
        return None

    content = prompt_path.read_text(encoding="utf-8")
    data = parse_prompt_md(content)

    return AdvisorInfo(
        id=advisor_id,
        name=data["name"],
        archetype=data["archetype"],
        philosophy=data["philosophy"],
        system_prompt=data["system_prompt"],
        expertise_areas=data["expertise_areas"],
        keywords=data["keywords"],
        path=advisor_path
    )


def load_all_advisors() -> dict[str, AdvisorInfo]:
    """Load all advisors."""
    advisors = {}

    # Load council advisors
    if COUNCIL_DIR.exists():
        for advisor_path in COUNCIL_DIR.iterdir():
            if advisor_path.is_dir():
                advisor = load_advisor(advisor_path.name, "council")
                if advisor:
                    advisors[advisor_path.name] = advisor

    # Load domain experts
    if DOMAIN_EXPERTS_DIR.exists():
        for advisor_path in DOMAIN_EXPERTS_DIR.iterdir():
            if advisor_path.is_dir():
                advisor = load_advisor(advisor_path.name, "domain-expert")
                if advisor:
                    advisors[advisor_path.name] = advisor

    return advisors


# Advisor ID to display name mapping
ADVISOR_NAMES = {
    "stoic": "The Architect of Resilience",
    "objectivist": "The Prime Mover",
    "zen": "The Mindful Essentialist",
    "wartime": "The Wartime General",
    "galactic": "The Galactic Engineer",
    "asymmetric": "The Asymmetric Strategist",
    "greechan": "The Founder's Advocate",
    "montalban": "The Mindful Technologist"
}
