"""Tests for the AgentExecutor class.

Tests tool routing, result handling, message accumulation,
and the agent loop logic using mocked Anthropic client.
"""

import sys
import os
from unittest.mock import MagicMock, patch
from dataclasses import dataclass

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'streamlit_app'))

from agent.executor import AgentExecutor, AgentResponse, ToolExecutionResult


# ============================================
# Mock helpers
# ============================================

def make_text_block(text):
    """Create a mock text content block."""
    block = MagicMock()
    block.type = "text"
    block.text = text
    return block


def make_tool_use_block(tool_id, name, tool_input):
    """Create a mock tool_use content block."""
    block = MagicMock()
    block.type = "tool_use"
    block.id = tool_id
    block.name = name
    block.input = tool_input
    return block


def make_api_response(content_blocks, stop_reason="end_turn"):
    """Create a mock Anthropic API response."""
    response = MagicMock()
    response.content = content_blocks
    response.stop_reason = stop_reason
    return response


def make_mock_registry(tool_results=None):
    """Create a mock SkillRegistry.

    Args:
        tool_results: dict mapping tool_name -> result dict.
                     If None, returns a default success result.
    """
    registry = MagicMock()
    registry.get_all_skills.return_value = []

    skill = MagicMock()
    if tool_results:
        def execute_side_effect(name, inp):
            return tool_results.get(name, {"error": f"Unknown tool: {name}"})
        skill.execute_tool.side_effect = execute_side_effect
    else:
        skill.execute_tool.return_value = {"studies": [], "total_count": 0}

    registry.find_skill_for_tool.return_value = skill
    return registry


# ============================================
# AgentResponse dataclass tests
# ============================================

class TestAgentResponse:
    """Tests for the AgentResponse dataclass."""

    def test_default_messages_is_empty_list(self):
        resp = AgentResponse(text="hello", tool_calls=[], tool_results=[], is_final=True)
        assert resp.messages == []

    def test_messages_field_exists(self):
        resp = AgentResponse(text="", tool_calls=[], tool_results=[], is_final=False, messages=[{"role": "user"}])
        assert len(resp.messages) == 1


class TestToolExecutionResult:
    """Tests for the ToolExecutionResult dataclass."""

    def test_success_result(self):
        result = ToolExecutionResult(
            tool_use_id="123", tool_name="search_studies",
            success=True, result={"studies": []}
        )
        assert result.success is True
        assert result.error is None

    def test_error_result(self):
        result = ToolExecutionResult(
            tool_use_id="456", tool_name="search_studies",
            success=False, result=None, error="Rate limit"
        )
        assert result.success is False
        assert result.error == "Rate limit"


# ============================================
# AgentExecutor tests
# ============================================

class TestAgentExecutorInit:
    """Tests for AgentExecutor initialization."""

    def test_defaults(self):
        client = MagicMock()
        registry = MagicMock()
        executor = AgentExecutor(client, registry)
        assert executor.model == "claude-sonnet-4-20250514"
        assert executor.max_tokens == 4096
        assert executor.max_iterations == 10

    def test_custom_params(self):
        client = MagicMock()
        registry = MagicMock()
        executor = AgentExecutor(client, registry, model="custom-model", max_tokens=2048, max_iterations=5)
        assert executor.model == "custom-model"
        assert executor.max_tokens == 2048
        assert executor.max_iterations == 5


class TestExecuteTool:
    """Tests for the execute_tool method."""

    def test_tool_found(self):
        client = MagicMock()
        registry = MagicMock()
        skill = MagicMock()
        skill.execute_tool.return_value = {"studies": [], "total_count": 0}
        registry.find_skill_for_tool.return_value = skill

        executor = AgentExecutor(client, registry)
        result = executor.execute_tool("search_studies", {"condition": "cancer"})
        skill.execute_tool.assert_called_once_with("search_studies", {"condition": "cancer"})
        assert "studies" in result

    def test_tool_not_found(self):
        client = MagicMock()
        registry = MagicMock()
        registry.find_skill_for_tool.return_value = None

        executor = AgentExecutor(client, registry)
        result = executor.execute_tool("nonexistent", {})
        assert result["success"] is False
        assert "not found" in result["error"]


class TestAgentExecutorRun:
    """Tests for the run() generator method."""

    def test_simple_text_response(self):
        """Claude responds with just text, no tool calls."""
        client = MagicMock()
        registry = make_mock_registry()

        response = make_api_response([make_text_block("Here are the results.")], stop_reason="end_turn")
        client.messages.create.return_value = response

        executor = AgentExecutor(client, registry)
        responses = list(executor.run("find cancer trials"))

        assert len(responses) == 1
        assert responses[0].is_final is True
        assert responses[0].text == "Here are the results."
        assert responses[0].tool_calls == []

    def test_single_tool_call_then_response(self):
        """Claude makes one tool call, gets result, then responds."""
        client = MagicMock()
        registry = make_mock_registry()

        # First call: Claude wants to use a tool
        tool_response = make_api_response(
            [
                make_text_block("Let me search for that."),
                make_tool_use_block("tool_1", "search_studies", {"condition": "lung cancer"})
            ],
            stop_reason="tool_use"
        )

        # Second call: Claude produces final response
        final_response = make_api_response(
            [make_text_block("I found 5 trials for lung cancer.")],
            stop_reason="end_turn"
        )

        client.messages.create.side_effect = [tool_response, final_response]

        executor = AgentExecutor(client, registry)
        responses = list(executor.run("lung cancer trials"))

        assert len(responses) == 2
        assert responses[0].is_final is False
        assert len(responses[0].tool_calls) == 1
        assert responses[0].tool_calls[0]['name'] == 'search_studies'
        assert responses[1].is_final is True
        assert 'found 5' in responses[1].text

    def test_max_iterations_reached(self):
        """When max iterations are exhausted, should yield final response."""
        client = MagicMock()
        registry = make_mock_registry()

        # Claude always wants to call tools (infinite loop)
        tool_response = make_api_response(
            [make_tool_use_block("tool_1", "search_studies", {"condition": "cancer"})],
            stop_reason="tool_use"
        )
        client.messages.create.return_value = tool_response

        executor = AgentExecutor(client, registry, max_iterations=3)
        responses = list(executor.run("cancer trials"))

        # Should have 3 intermediate + 1 final
        assert len(responses) == 4
        assert responses[-1].is_final is True
        assert "Maximum iterations" in responses[-1].text

    def test_messages_accumulated(self):
        """Messages list should grow across iterations."""
        client = MagicMock()
        registry = make_mock_registry()

        tool_response = make_api_response(
            [make_tool_use_block("t1", "search_studies", {"condition": "cancer"})],
            stop_reason="tool_use"
        )
        final_response = make_api_response(
            [make_text_block("Done")],
            stop_reason="end_turn"
        )
        client.messages.create.side_effect = [tool_response, final_response]

        executor = AgentExecutor(client, registry)
        responses = list(executor.run("cancer trials"))

        # Final response should have full message history
        final_messages = responses[-1].messages
        # At minimum: user message, assistant tool_use, user tool_result, assistant final
        assert len(final_messages) >= 4

    def test_conversation_history_preserved(self):
        """Passing conversation_history should prepend to messages."""
        client = MagicMock()
        registry = make_mock_registry()

        final_response = make_api_response(
            [make_text_block("Based on our previous discussion...")],
            stop_reason="end_turn"
        )
        client.messages.create.return_value = final_response

        history = [
            {"role": "user", "content": "find breast cancer trials"},
            {"role": "assistant", "content": "I found 10 trials."}
        ]

        executor = AgentExecutor(client, registry)
        responses = list(executor.run("tell me more about the first one", conversation_history=history))

        # Messages should include history + new user message + assistant response
        final_messages = responses[-1].messages
        assert len(final_messages) >= 4  # 2 history + 1 new user + 1 assistant

    def test_partial_result_treated_as_success(self):
        """Results with both 'error' and 'studies' should be treated as success."""
        client = MagicMock()

        # Registry returns partial results
        registry = make_mock_registry(tool_results={
            "search_all_results": {
                "error": "Rate limit after 2 pages",
                "studies": [{"nct_id": "NCT001"}, {"nct_id": "NCT002"}],
                "total_retrieved": 20
            }
        })

        tool_response = make_api_response(
            [make_tool_use_block("t1", "search_all_results", {"condition": "cancer"})],
            stop_reason="tool_use"
        )
        final_response = make_api_response(
            [make_text_block("Found some results despite rate limiting.")],
            stop_reason="end_turn"
        )
        client.messages.create.side_effect = [tool_response, final_response]

        executor = AgentExecutor(client, registry)
        responses = list(executor.run("find all cancer trials"))

        # The intermediate response should show tool result as success
        intermediate = responses[0]
        assert len(intermediate.tool_results) == 1
        assert intermediate.tool_results[0].success is True

    def test_wrapped_result_success_field(self):
        """Results with explicit 'success' key should use it directly."""
        client = MagicMock()

        registry = make_mock_registry(tool_results={
            "search_studies": {"success": True, "result": {"studies": []}}
        })

        tool_response = make_api_response(
            [make_tool_use_block("t1", "search_studies", {"condition": "cancer"})],
            stop_reason="tool_use"
        )
        final_response = make_api_response(
            [make_text_block("No results found.")],
            stop_reason="end_turn"
        )
        client.messages.create.side_effect = [tool_response, final_response]

        executor = AgentExecutor(client, registry)
        responses = list(executor.run("find cancer trials"))
        assert responses[0].tool_results[0].success is True

    def test_multiple_text_blocks_joined(self):
        """Multiple text blocks should be joined with newlines."""
        client = MagicMock()
        registry = make_mock_registry()

        response = make_api_response(
            [make_text_block("First paragraph."), make_text_block("Second paragraph.")],
            stop_reason="end_turn"
        )
        client.messages.create.return_value = response

        executor = AgentExecutor(client, registry)
        responses = list(executor.run("question"))

        assert "First paragraph." in responses[0].text
        assert "Second paragraph." in responses[0].text


class TestGetSystemPrompt:
    """Tests for the system prompt builder."""

    def test_contains_base_guidelines(self):
        client = MagicMock()
        registry = MagicMock()
        registry.get_all_skills.return_value = []

        executor = AgentExecutor(client, registry)
        prompt = executor.get_system_prompt()
        assert 'clinical trials' in prompt.lower()
        assert 'ClinicalTrials.gov' in prompt or 'clinicaltrials.gov' in prompt.lower()

    def test_includes_skill_context(self):
        client = MagicMock()
        registry = MagicMock()

        skill = MagicMock()
        skill.metadata.name = "test_skill"
        skill.get_system_context.return_value = "This is test skill context."
        registry.get_all_skills.return_value = [skill]

        executor = AgentExecutor(client, registry)
        prompt = executor.get_system_prompt()
        assert "test_skill" in prompt
        assert "This is test skill context." in prompt
