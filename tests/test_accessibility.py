"""
tests/test_accessibility.py — Unit tests for accessibility.py

All tests use pure-function logic only — no LLM calls, no I/O.
"""

import pytest

from app.accessibility import (
    check_accessibility_needs,
    get_accessible_route,
    get_nearest_accessible_restroom,
    is_crowd_density_high_at_accessible_gate,
)

# ── Fixtures ──────────────────────────────────────────────────────────────────

@pytest.fixture
def full_zones() -> dict:
    """Full zones fixture mirroring zones.json structure."""
    return {
        "sections": {
            "Section C": {
                "nearest_gates": ["Gate 3", "Gate 5"],
                "accessible_gate": "Gate 5",
                "level": "Lower Bowl",
                "concourse": "East Concourse",
            },
            "Section E": {
                "nearest_gates": ["Gate 7", "Gate 9"],
                "accessible_gate": "Gate 7",
                "level": "Upper Bowl",
                "concourse": "South Plaza",
            },
        },
        "accessible_restrooms": {
            "East Concourse": "Level 1, near Gate 5 — 30m past security",
            "South Plaza": "Level 1, near Gate 11 — 40m from turnstiles",
        },
        "accessible_routes": {
            "Gate 5 to Section C": (
                "Enter Gate 5 → elevator to Level 1 → blue tactile path → Section C"
            ),
            "Gate 7 to Section E": (
                "Enter Gate 7 → elevator B → Level 3 → Section E wheelchair bays"
            ),
        },
        "sensory_friendly_zones": [
            {
                "name": "Quiet Room A",
                "location": "Gate 5 — Level 1, Room 112",
                "amenities": ["noise-cancelling environment", "dimmed lighting"],
            }
        ],
    }


@pytest.fixture
def wheelchair_profile() -> dict:
    """Profile with wheelchair need."""
    return {
        "seat_section": "Section C",
        "accessibility_needs": ["wheelchair"],
    }


@pytest.fixture
def sensory_profile() -> dict:
    """Profile with sensory need."""
    return {
        "seat_section": "Section C",
        "accessibility_needs": ["sensory"],
    }


@pytest.fixture
def combined_profile() -> dict:
    """Profile with multiple accessibility needs."""
    return {
        "seat_section": "Section C",
        "accessibility_needs": ["wheelchair", "sensory", "hearing"],
    }


@pytest.fixture
def no_needs_profile() -> dict:
    """Profile with no accessibility needs."""
    return {
        "seat_section": "Section C",
        "accessibility_needs": [],
    }


@pytest.fixture
def sample_context() -> dict:
    """Minimal context fixture for accessibility tests."""
    return {
        "kickoff_in_minutes": 18,
        "crowd_density": {
            "Gate 5": "low",
            "Gate 7": "high",
        },
    }


# ── check_accessibility_needs tests ───────────────────────────────────────────

class TestCheckAccessibilityNeeds:
    def test_no_needs_returns_empty_list(self, no_needs_profile, sample_context, full_zones):
        """Profile with no accessibility needs must return an empty flag list."""
        flags = check_accessibility_needs(no_needs_profile, sample_context, full_zones)
        assert flags == []

    def test_wheelchair_returns_nonempty_list(self, wheelchair_profile, sample_context, full_zones):
        """Wheelchair need must produce at least one accessibility flag."""
        flags = check_accessibility_needs(wheelchair_profile, sample_context, full_zones)
        assert len(flags) > 0

    def test_wheelchair_flag_mentions_accessible_gate(
        self, wheelchair_profile, sample_context, full_zones
    ):
        """Wheelchair flags must reference the accessible gate (Gate 5 for Section C)."""
        flags = check_accessibility_needs(wheelchair_profile, sample_context, full_zones)
        combined = " ".join(flags)
        assert "Gate 5" in combined

    def test_sensory_flag_mentions_quiet_room(
        self, sensory_profile, sample_context, full_zones
    ):
        """Sensory need flags must reference the quiet room from zones data."""
        flags = check_accessibility_needs(sensory_profile, sample_context, full_zones)
        combined = " ".join(flags)
        assert "Quiet Room" in combined or "sensory" in combined.lower()

    def test_urgency_flag_triggered_under_threshold(
        self, wheelchair_profile, full_zones
    ):
        """Urgency flag must appear when kickoff is under the urgent threshold (20 min)."""
        urgent_context = {"kickoff_in_minutes": 15, "crowd_density": {}}
        flags = check_accessibility_needs(wheelchair_profile, urgent_context, full_zones)
        combined = " ".join(flags)
        assert "Urgency" in combined or "15" in combined

    def test_urgency_flag_absent_with_plenty_of_time(
        self, wheelchair_profile, full_zones
    ):
        """Urgency flag must NOT appear when kickoff is far away (>= 20 min)."""
        relaxed_context = {"kickoff_in_minutes": 60, "crowd_density": {}}
        flags = check_accessibility_needs(wheelchair_profile, relaxed_context, full_zones)
        combined = " ".join(flags)
        assert "Urgency" not in combined

    def test_combined_needs_produce_multiple_flag_categories(
        self, combined_profile, sample_context, full_zones
    ):
        """Multiple accessibility needs must each contribute flags."""
        flags = check_accessibility_needs(combined_profile, sample_context, full_zones)
        combined = " ".join(flags)
        # Wheelchair: gate reference; Sensory: quiet room; Hearing: hearing loop
        assert "Gate" in combined
        assert len(flags) >= 4  # At least wheelchair + sensory + hearing + route flags

    def test_returns_list_of_strings(self, wheelchair_profile, sample_context, full_zones):
        """Return type must be a list of strings."""
        flags = check_accessibility_needs(wheelchair_profile, sample_context, full_zones)
        assert isinstance(flags, list)
        assert all(isinstance(f, str) for f in flags)


# ── get_accessible_route tests ────────────────────────────────────────────────

class TestGetAccessibleRoute:
    def test_returns_route_for_known_section(self, full_zones):
        """Known section with matching route must return the route description."""
        route = get_accessible_route("Section C", full_zones)
        assert "Gate 5" in route
        assert len(route) > 10

    def test_unknown_section_returns_fallback_string(self, full_zones):
        """Unknown section must return a non-empty fallback string."""
        route = get_accessible_route("Section Z", full_zones)
        assert isinstance(route, str)
        assert len(route) > 0

    def test_always_returns_string(self, full_zones):
        """get_accessible_route must always return a string."""
        result = get_accessible_route("Section C", full_zones)
        assert isinstance(result, str)

    def test_empty_zones_returns_volunteer_message(self):
        """Empty zones dict must return the volunteer fallback message."""
        route = get_accessible_route("Section C", {})
        assert "volunteer" in route.lower()


# ── get_nearest_accessible_restroom tests ────────────────────────────────────

class TestGetNearestAccessibleRestroom:
    def test_returns_restroom_for_known_section(self, full_zones):
        """Section C maps to East Concourse which has a known restroom entry."""
        restroom = get_nearest_accessible_restroom("Section C", full_zones)
        assert "Gate 5" in restroom or "Level 1" in restroom

    def test_unknown_section_returns_fallback(self, full_zones):
        """Unknown section must return a non-empty fallback string."""
        restroom = get_nearest_accessible_restroom("Section X", full_zones)
        assert isinstance(restroom, str)
        assert len(restroom) > 0

    def test_always_returns_string(self, full_zones):
        """get_nearest_accessible_restroom must always return a string."""
        assert isinstance(get_nearest_accessible_restroom("Section E", full_zones), str)


# ── is_crowd_density_high_at_accessible_gate tests ───────────────────────────

class TestCrowdDensityCheck:
    def test_high_density_returns_true(self, full_zones):
        """If the accessible gate has high density, return True."""
        context = {"crowd_density": {"Gate 7": "high"}}
        result = is_crowd_density_high_at_accessible_gate("Section E", full_zones, context)
        assert result is True

    def test_low_density_returns_false(self, full_zones):
        """If the accessible gate has low density, return False."""
        context = {"crowd_density": {"Gate 5": "low"}}
        result = is_crowd_density_high_at_accessible_gate("Section C", full_zones, context)
        assert result is False

    def test_missing_gate_data_returns_false(self, full_zones):
        """Missing gate in crowd_density must return False (not raise)."""
        context = {"crowd_density": {}}
        result = is_crowd_density_high_at_accessible_gate("Section C", full_zones, context)
        assert result is False

    def test_unknown_section_does_not_raise(self, full_zones):
        """Unknown section must not raise an exception."""
        context = {"crowd_density": {"Gate 5": "high"}}
        result = is_crowd_density_high_at_accessible_gate("Section Z", full_zones, context)
        assert isinstance(result, bool)
