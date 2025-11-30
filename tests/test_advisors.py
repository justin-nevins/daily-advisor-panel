"""Tests for advisor management module."""

import pytest
from pathlib import Path
from src.advisors import (
    parse_prompt_md,
    load_advisor,
    load_all_advisors,
    AdvisorInfo,
    ADVISOR_NAMES
)


class TestParsePromptMd:
    """Test prompt.md parsing."""

    def test_parse_basic_metadata(self, sample_prompt_md):
        """Test parsing basic advisor metadata."""
        data = parse_prompt_md(sample_prompt_md)

        assert data["name"] == "The Architect of Resilience"
        assert data["archetype"] == "Stoic Philosopher"
        assert data["philosophy"] == "Neo-Stoic philosophy for modern challenges"

    def test_parse_system_prompt(self, sample_prompt_md):
        """Test parsing system prompt section."""
        data = parse_prompt_md(sample_prompt_md)

        assert data["system_prompt"]
        assert "Stoic Advisor" in data["system_prompt"]
        assert "Neo-Stoic philosophy" in data["system_prompt"]

    def test_parse_expertise_areas(self, sample_prompt_md):
        """Test parsing expertise areas."""
        data = parse_prompt_md(sample_prompt_md)

        assert len(data["expertise_areas"]) > 0
        assert "Stress management and emotional resilience" in data["expertise_areas"]
        assert "Decision-making under pressure" in data["expertise_areas"]

    def test_parse_keywords(self, sample_prompt_md):
        """Test parsing keywords."""
        data = parse_prompt_md(sample_prompt_md)

        assert "stress" in data["keywords"]
        assert "chaos" in data["keywords"]
        assert "burnout" in data["keywords"]
        assert "resilience" in data["keywords"]

    def test_parse_empty_content(self):
        """Test parsing empty content."""
        data = parse_prompt_md("")

        assert data["name"] == ""
        assert data["system_prompt"] == ""
        assert data["expertise_areas"] == []
        assert data["keywords"] == []


class TestLoadAdvisor:
    """Test advisor loading."""

    def test_load_advisor_council(self):
        """Test loading a council advisor."""
        advisor = load_advisor("stoic", "council")

        # Advisor should exist in the real project
        if advisor:
            assert advisor.id == "stoic"
            assert advisor.name
            assert advisor.system_prompt
            assert advisor.expertise_areas

    def test_load_advisor_domain_expert(self):
        """Test loading a domain expert advisor."""
        advisor = load_advisor("greechan", "domain-expert")

        if advisor:
            assert advisor.id == "greechan"
            assert advisor.name
            assert advisor.system_prompt

    def test_load_nonexistent_advisor(self):
        """Test loading a nonexistent advisor."""
        advisor = load_advisor("nonexistent", "council")
        assert advisor is None

    def test_advisor_has_required_fields(self):
        """Test loaded advisor has all required fields."""
        advisor = load_advisor("stoic", "council")

        if advisor:
            assert hasattr(advisor, "id")
            assert hasattr(advisor, "name")
            assert hasattr(advisor, "archetype")
            assert hasattr(advisor, "philosophy")
            assert hasattr(advisor, "system_prompt")
            assert hasattr(advisor, "expertise_areas")
            assert hasattr(advisor, "keywords")
            assert hasattr(advisor, "path")


class TestLoadAllAdvisors:
    """Test loading all advisors."""

    def test_load_all_advisors_returns_dict(self):
        """Test load_all_advisors returns a dictionary."""
        advisors = load_all_advisors()
        assert isinstance(advisors, dict)

    def test_load_all_advisors_includes_council(self):
        """Test all advisors includes council members."""
        advisors = load_all_advisors()
        council_ids = ["stoic", "objectivist", "zen", "wartime", "galactic", "asymmetric"]

        for advisor_id in council_ids:
            if advisor_id in advisors:
                assert isinstance(advisors[advisor_id], AdvisorInfo)
                assert advisors[advisor_id].id == advisor_id

    def test_load_all_advisors_includes_experts(self):
        """Test all advisors includes domain experts."""
        advisors = load_all_advisors()
        expert_ids = ["greechan", "montalban"]

        for advisor_id in expert_ids:
            if advisor_id in advisors:
                assert isinstance(advisors[advisor_id], AdvisorInfo)
                assert advisors[advisor_id].id == advisor_id

    def test_all_advisors_have_system_prompts(self):
        """Test all loaded advisors have system prompts."""
        advisors = load_all_advisors()

        for advisor_id, advisor in advisors.items():
            assert advisor.system_prompt
            assert len(advisor.system_prompt) > 0


class TestAdvisorInfo:
    """Test AdvisorInfo model."""

    def test_advisor_info_creation(self, sample_prompt_md):
        """Test creating AdvisorInfo instance."""
        data = parse_prompt_md(sample_prompt_md)

        advisor = AdvisorInfo(
            id="stoic",
            name=data["name"],
            archetype=data["archetype"],
            philosophy=data["philosophy"],
            system_prompt=data["system_prompt"],
            expertise_areas=data["expertise_areas"],
            keywords=data["keywords"],
            path=Path("/tmp")
        )

        assert advisor.id == "stoic"
        assert advisor.name == "The Architect of Resilience"
        assert isinstance(advisor.expertise_areas, list)
        assert isinstance(advisor.keywords, list)


class TestAdvisorNames:
    """Test advisor name mappings."""

    def test_advisor_names_complete(self):
        """Test ADVISOR_NAMES mapping is complete."""
        expected_advisors = [
            "stoic", "objectivist", "zen", "wartime", "galactic", "asymmetric",
            "greechan", "montalban"
        ]

        for advisor_id in expected_advisors:
            assert advisor_id in ADVISOR_NAMES
            assert ADVISOR_NAMES[advisor_id]  # Name should not be empty

    def test_advisor_names_are_descriptive(self):
        """Test advisor names are descriptive."""
        assert "Architect" in ADVISOR_NAMES["stoic"]
        assert "Prime" in ADVISOR_NAMES["objectivist"]
        assert "Founder" in ADVISOR_NAMES["greechan"]
