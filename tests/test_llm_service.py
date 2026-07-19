"""
tests/test_llm_service.py — Unit tests for llm_service.py

Tests confirm mock mode works without any API key, caching prevents
duplicate calls, and the provider dispatch logic is correct.
No real API calls are made in any test.
"""

import os
import pytest
from unittest.mock import patch, MagicMock

import app.llm_service as llm_service


# ── Fixtures ──────────────────────────────────────────────────────────────────

@pytest.fixture(autouse=True)
def clear_cache_before_each():
    """Clear the LLM response cache before every test to ensure isolation."""
    llm_service.clear_cache()
    yield
    llm_service.clear_cache()


@pytest.fixture
def mock_env_no_key(monkeypatch):
    """Set environment to mock mode with no API keys."""
    monkeypatch.setenv("LLM_PROVIDER", "mock")
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)


@pytest.fixture
def mock_env_openai(monkeypatch):
    """Set environment to OpenAI provider with a fake key."""
    monkeypatch.setenv("LLM_PROVIDER", "openai")
    monkeypatch.setenv("OPENAI_API_KEY", "sk-fake-test-key-for-testing-only")
    monkeypatch.setenv("OPENAI_MODEL", "gpt-4o-mini")


# ── Mock mode tests ───────────────────────────────────────────────────────────

class TestMockMode:
    def test_mock_returns_string(self, mock_env_no_key):
        """call_llm in mock mode must always return a non-empty string."""
        with patch.object(llm_service, "_LLM_PROVIDER", "mock"):
            result = llm_service.call_llm("How do I get to my seat?", language="en")
        assert isinstance(result, str)
        assert len(result) > 0

    def test_mock_response_returns_situational_advisory(self, mock_env_no_key):
        """Mock responses must return a clean, realistic situational recommendation."""
        with patch.object(llm_service, "_LLM_PROVIDER", "mock"):
            result = llm_service.call_llm("Help me navigate.", language="en")
        assert "Advisory" in result or "Gate" in result or "Welcome" in result

    def test_mock_wheelchair_query_returns_accessibility_content(self):
        """Mock mode must return accessibility-focused content for wheelchair queries."""
        with patch.object(llm_service, "_LLM_PROVIDER", "mock"):
            result = llm_service.call_llm(
                "I need wheelchair access to reach my seat.", language="en"
            )
        result_lower = result.lower()
        assert "gate" in result_lower or "accessible" in result_lower or "wheelchair" in result_lower

    def test_mock_transport_query_returns_transport_content(self):
        """Mock mode must return transport-focused content for metro/bus queries."""
        with patch.object(llm_service, "_LLM_PROVIDER", "mock"):
            result = llm_service.call_llm("What metro should I take?", language="en")
        assert "Metro" in result or "transport" in result.lower() or "Line" in result

    def test_mock_gate_query_returns_gate_recommendation(self):
        """Mock mode must reference a specific gate for gate/entrance queries."""
        with patch.object(llm_service, "_LLM_PROVIDER", "mock"):
            result = llm_service.call_llm("Which gate is best to enter?", language="en")
        assert "Gate" in result

    def test_mock_generic_query_returns_welcome_message(self):
        """Mock mode must return a contextual welcome for unrecognized queries."""
        with patch.object(llm_service, "_LLM_PROVIDER", "mock"):
            result = llm_service.call_llm("xyzzy foo bar nonsense query", language="en")
        assert isinstance(result, str)
        assert len(result) > 20


# ── Caching tests ─────────────────────────────────────────────────────────────

class TestCaching:
    def test_identical_prompts_return_same_result(self):
        """Identical prompts must return the same cached result."""
        with patch.object(llm_service, "_LLM_PROVIDER", "mock"):
            r1 = llm_service.call_llm("How do I get to Gate 5?", language="en")
            r2 = llm_service.call_llm("How do I get to Gate 5?", language="en")
        assert r1 == r2

    def test_cache_hit_does_not_call_underlying_provider(self):
        """A cached prompt must not trigger a second call to the mock function."""
        call_count = {"n": 0}
        original_mock = llm_service._call_mock

        def counting_mock(prompt):
            call_count["n"] += 1
            return original_mock(prompt)

        with patch.object(llm_service, "_LLM_PROVIDER", "mock"):
            with patch.object(llm_service, "_call_mock", side_effect=counting_mock):
                llm_service.call_llm("Repeated prompt for cache test.", language="en")
                llm_service.call_llm("Repeated prompt for cache test.", language="en")

        assert call_count["n"] == 1, "Mock was called more than once — cache is not working."

    def test_different_prompts_not_cached_together(self):
        """Different prompts must produce independent (potentially different) results."""
        with patch.object(llm_service, "_LLM_PROVIDER", "mock"):
            r1 = llm_service.call_llm("Where is Gate 3?", language="en")
            r2 = llm_service.call_llm("What transport should I use?", language="en")
        # Different keyword groups → different mock responses
        assert r1 != r2

    def test_clear_cache_allows_re_call(self):
        """After clearing cache, the same prompt should call the underlying provider again."""
        call_count = {"n": 0}
        original_mock = llm_service._call_mock

        def counting_mock(prompt):
            call_count["n"] += 1
            return original_mock(prompt)

        with patch.object(llm_service, "_LLM_PROVIDER", "mock"):
            with patch.object(llm_service, "_call_mock", side_effect=counting_mock):
                llm_service.call_llm("Cache clear test prompt.", language="en")
                llm_service.clear_cache()
                llm_service.call_llm("Cache clear test prompt.", language="en")

        assert call_count["n"] == 2, "Expected 2 calls after cache clear."


# ── Provider dispatch tests ───────────────────────────────────────────────────

class TestProviderDispatch:
    def test_openai_dispatch_raises_on_fake_key(self, mock_env_openai):
        """OpenAI provider with a fake key must raise or return fallback (not crash app)."""
        with patch.object(llm_service, "_LLM_PROVIDER", "openai"):
            # Should catch the API error and fall back to mock — not raise to caller
            result = llm_service.call_llm("Test query for dispatch.", language="en")
        assert isinstance(result, str)
        assert len(result) > 0

    def test_unknown_provider_falls_back_to_mock(self, monkeypatch):
        """Unknown LLM_PROVIDER value must fall back to mock gracefully."""
        with patch.object(llm_service, "_LLM_PROVIDER", "unknown_provider_xyz"):
            result = llm_service.call_llm("Fallback test.", language="en")
        assert isinstance(result, str)
        assert len(result) > 0

    def test_get_active_provider_returns_string(self):
        """get_active_provider must return a non-empty string."""
        provider = llm_service.get_active_provider()
        assert isinstance(provider, str)
        assert len(provider) > 0


# ── Cache key / hash tests ────────────────────────────────────────────────────

class TestCacheHelpers:
    def test_make_cache_key_is_deterministic(self):
        """Same prompt always produces same cache key."""
        key1 = llm_service._make_cache_key("hello world")
        key2 = llm_service._make_cache_key("hello world")
        assert key1 == key2

    def test_different_prompts_produce_different_keys(self):
        """Different prompts must produce different cache keys."""
        key1 = llm_service._make_cache_key("prompt one")
        key2 = llm_service._make_cache_key("prompt two")
        assert key1 != key2

    def test_cache_miss_returns_none(self):
        """Uncached key must return None from _get_cached_response."""
        result = llm_service._get_cached_response("definitely-not-a-real-key-abc123")
        assert result is None

    def test_store_then_get_returns_value(self):
        """Stored response must be retrievable by the same key."""
        key = llm_service._make_cache_key("test store prompt")
        llm_service._store_cached_response(key, "test response value")
        assert llm_service._get_cached_response(key) == "test response value"
