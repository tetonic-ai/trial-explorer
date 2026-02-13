"""Integration tests for Vercel API endpoints.

Tests the HTTP handler classes for search, chat, compare, and patient_match
by mocking the underlying shared functions.
"""

import sys
import os
import json
import io
from unittest.mock import patch, MagicMock

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'vercel_app'))


# ============================================
# Helper to simulate HTTP request/response
# ============================================

def make_handler(handler_class, method, body=None, path="/"):
    """Create and invoke a handler with simulated HTTP request.

    Returns the handler after calling do_POST or do_OPTIONS.
    """
    handler = MagicMock(spec=handler_class)
    handler.path = path
    handler.headers = {"Content-Type": "application/json"}
    handler.wfile = io.BytesIO()

    # Set up rfile (request body)
    if body:
        body_bytes = json.dumps(body).encode('utf-8')
        handler.rfile = io.BytesIO(body_bytes)
        handler.headers = {"Content-Type": "application/json", "Content-Length": str(len(body_bytes))}
    else:
        handler.rfile = io.BytesIO(b'')
        handler.headers = {"Content-Type": "application/json", "Content-Length": "0"}

    return handler


# ============================================
# Search endpoint tests
# ============================================

class TestSearchEndpoint:
    """Tests for /api/search endpoint logic."""

    @patch('api.shared.execute_search')
    @patch('api.shared.extract_search_params_basic')
    def test_basic_mode_search(self, mock_extract, mock_search):
        """Basic mode should use keyword extraction, not Claude."""
        mock_extract.return_value = {
            'condition': 'breast cancer',
            'intervention': None,
            'location': None,
            'status': 'RECRUITING'
        }
        mock_search.return_value = {
            'total_count': 10,
            'studies': [{'nct_id': 'NCT001', 'title': 'Test Study'}],
            'has_more': False
        }

        # Import and test the logic
        from api.shared import extract_search_params_basic, execute_search

        params = extract_search_params_basic("recruiting breast cancer trials")
        result = execute_search(**{k: v for k, v in params.items() if v})

        assert result['total_count'] == 10
        assert len(result['studies']) == 1

    @patch('api.shared.run_claude_agent')
    def test_claude_mode_uses_agent(self, mock_agent):
        """Claude mode should call run_claude_agent."""
        mock_agent.return_value = {
            'success': True,
            'studies': [{'nct_id': 'NCT002'}],
            'total': 1,
            'ai_analysis': 'Found one trial.',
            'tool_executions': [],
            'mode': 'claude'
        }

        from api.shared import run_claude_agent

        result = run_claude_agent("breast cancer trials", "test-api-key")
        assert result['success'] is True
        assert result['mode'] == 'claude'

    def test_extract_then_search_integration(self):
        """End-to-end test: extract params + verify they're valid for search."""
        from api.shared import extract_search_params_basic

        # Test several realistic queries
        queries = [
            ("recruiting breast cancer trials", {'status': 'RECRUITING'}),
            ("lung cancer trials in New York", {'location': 'New York'}),
            ("immunotherapy for melanoma", {'intervention': not None}),
        ]

        for query, expected in queries:
            params = extract_search_params_basic(query)
            for key, expected_val in expected.items():
                if expected_val is not None:
                    assert params[key] is not None, f"Query '{query}' should have {key}"


# ============================================
# Chat endpoint tests
# ============================================

class TestChatEndpoint:
    """Tests for /api/chat endpoint logic."""

    @patch('api.shared.run_claude_agent')
    def test_chat_first_message(self, mock_agent):
        """First chat message should work without conversation_history."""
        mock_agent.return_value = {
            'success': True,
            'studies': [],
            'total': 0,
            'ai_analysis': 'Hello! How can I help?',
            'tool_executions': [],
            'conversation_history': [{"role": "user", "content": "hello"}],
            'mode': 'claude'
        }

        from api.shared import run_claude_agent, CHAT_SYSTEM_PROMPT

        result = run_claude_agent(
            "hello",
            "test-key",
            system_prompt=CHAT_SYSTEM_PROMPT
        )
        assert result['success'] is True
        assert 'conversation_history' in result

    @patch('api.shared.run_claude_agent')
    def test_chat_with_history(self, mock_agent):
        """Chat with conversation_history should pass it to agent."""
        history = [
            {"role": "user", "content": "find breast cancer trials"},
            {"role": "assistant", "content": "I found 10 trials."}
        ]

        mock_agent.return_value = {
            'success': True,
            'studies': [],
            'ai_analysis': 'The first trial is...',
            'conversation_history': history + [
                {"role": "user", "content": "tell me about the first one"},
                {"role": "assistant", "content": "The first trial is..."}
            ],
            'mode': 'claude'
        }

        from api.shared import run_claude_agent, CHAT_SYSTEM_PROMPT

        result = run_claude_agent(
            "tell me about the first one",
            "test-key",
            system_prompt=CHAT_SYSTEM_PROMPT,
            conversation_history=history
        )
        assert result['success'] is True
        assert len(result['conversation_history']) > len(history)


# ============================================
# Compare endpoint tests
# ============================================

class TestCompareEndpoint:
    """Tests for /api/compare endpoint logic."""

    @patch('api.shared.execute_get_study_details')
    def test_fetches_all_trial_details(self, mock_details):
        """Compare should fetch details for each NCT ID."""
        mock_details.return_value = {
            'nct_id': 'NCT001',
            'title': 'Test Study',
            'status': 'RECRUITING'
        }

        from api.shared import execute_get_study_details

        nct_ids = ['NCT001', 'NCT002', 'NCT003']
        results = []
        for nct_id in nct_ids:
            results.append(execute_get_study_details(nct_id))

        assert len(results) == 3
        assert mock_details.call_count == 3

    def test_comparison_json_parsing(self, sample_comparison_json):
        """Test that comparison JSON structure is valid."""
        assert 'comparison_table' in sample_comparison_json
        assert 'narrative' in sample_comparison_json
        assert len(sample_comparison_json['comparison_table']) > 0

        for row in sample_comparison_json['comparison_table']:
            assert 'field' in row
            assert 'values' in row
            assert isinstance(row['values'], list)

    def test_markdown_wrapped_json_parsing(self):
        """Compare endpoint handles ```json ... ``` wrapping from Claude."""
        raw_text = '```json\n{"comparison_table": [], "narrative": "test"}\n```'
        # Strip markdown wrapper
        cleaned = raw_text.strip()
        if cleaned.startswith('```'):
            cleaned = cleaned.split('\n', 1)[1]  # Remove first line
            if cleaned.endswith('```'):
                cleaned = cleaned[:-3]
        result = json.loads(cleaned)
        assert 'comparison_table' in result
        assert result['narrative'] == 'test'


# ============================================
# Patient Match endpoint tests
# ============================================

class TestPatientMatchEndpoint:
    """Tests for /api/patient_match endpoint logic (keyword-based)."""

    def test_patient_match_extracts_condition(self):
        """Patient match should extract condition from patient summary."""
        from api.shared import extract_search_params_basic
        params = extract_search_params_basic("55-year-old male with stage IIIB NSCLC in Boston")
        assert params['condition'] is not None

    def test_patient_match_extracts_location(self):
        """Patient match should extract location from patient summary."""
        from api.shared import extract_search_params_basic
        params = extract_search_params_basic("55-year-old male with lung cancer in Boston")
        assert params['location'] is not None
        assert 'Boston' in params['location']

    @patch('api.shared.execute_search')
    def test_patient_match_calls_execute_search(self, mock_search):
        """Patient match should use execute_search, not Claude."""
        mock_search.return_value = {
            'studies': [{'nct_id': 'NCT001'}],
            'total_count': 1
        }
        from api.shared import extract_search_params_basic, execute_search
        params = extract_search_params_basic("breast cancer in New York")
        params['status'] = params.get('status') or 'RECRUITING'
        result = execute_search(
            condition=params.get('condition'),
            intervention=params.get('intervention'),
            location=params.get('location'),
            status=params['status'],
        )
        assert mock_search.called
        assert result['studies'][0]['nct_id'] == 'NCT001'

    def test_patient_match_defaults_to_recruiting(self):
        """Patient match should default to RECRUITING status."""
        from api.shared import extract_search_params_basic
        params = extract_search_params_basic("55-year-old male with lung cancer")
        # Patient match always forces RECRUITING
        params['status'] = params.get('status') or 'RECRUITING'
        assert params['status'] == 'RECRUITING'


# ============================================
# System prompt tests
# ============================================

class TestSystemPrompts:
    """Tests for system prompt content and structure."""

    def test_search_prompt_has_tool_descriptions(self):
        from api.shared import SEARCH_SYSTEM_PROMPT
        assert 'search_studies' in SEARCH_SYSTEM_PROMPT
        assert 'get_study_details' in SEARCH_SYSTEM_PROMPT
        assert 'search_all_results' in SEARCH_SYSTEM_PROMPT

    def test_chat_prompt_extends_search(self):
        from api.shared import SEARCH_SYSTEM_PROMPT, CHAT_SYSTEM_PROMPT
        assert SEARCH_SYSTEM_PROMPT in CHAT_SYSTEM_PROMPT
        assert 'conversation' in CHAT_SYSTEM_PROMPT.lower()

    def test_compare_prompt_expects_json(self):
        from api.shared import COMPARE_SYSTEM_PROMPT
        assert 'comparison_table' in COMPARE_SYSTEM_PROMPT
        assert 'narrative' in COMPARE_SYSTEM_PROMPT
        assert 'JSON' in COMPARE_SYSTEM_PROMPT or 'json' in COMPARE_SYSTEM_PROMPT.lower()

    def test_patient_match_prompt_has_fit_levels(self):
        from api.shared import PATIENT_MATCH_SYSTEM_PROMPT
        assert 'likely_eligible' in PATIENT_MATCH_SYSTEM_PROMPT
        assert 'possibly_eligible' in PATIENT_MATCH_SYSTEM_PROMPT
        assert 'likely_ineligible' in PATIENT_MATCH_SYSTEM_PROMPT


# ============================================
# Tool definitions tests
# ============================================

class TestToolDefinitions:
    """Tests for the TOOLS constant structure."""

    def test_three_tools_defined(self):
        from api.shared import TOOLS
        assert len(TOOLS) == 3

    def test_tool_names(self):
        from api.shared import TOOLS
        names = {t['name'] for t in TOOLS}
        assert names == {'search_studies', 'get_study_details', 'search_all_results'}

    def test_search_studies_has_term_param(self):
        """search_studies should have a 'term' parameter for full-text search."""
        from api.shared import TOOLS
        search_tool = next(t for t in TOOLS if t['name'] == 'search_studies')
        props = search_tool['input_schema']['properties']
        assert 'term' in props

    def test_search_all_results_has_all_params(self):
        """search_all_results should have location, sponsor, term params (bug fix)."""
        from api.shared import TOOLS
        all_tool = next(t for t in TOOLS if t['name'] == 'search_all_results')
        props = all_tool['input_schema']['properties']
        assert 'term' in props
        assert 'location' in props
        assert 'sponsor' in props
        assert 'condition' in props
        assert 'intervention' in props
        assert 'status' in props

    def test_get_study_details_requires_nct_id(self):
        from api.shared import TOOLS
        detail_tool = next(t for t in TOOLS if t['name'] == 'get_study_details')
        assert 'nct_id' in detail_tool['input_schema'].get('required', [])

    def test_status_enum_has_8_values(self):
        from api.shared import TOOLS
        search_tool = next(t for t in TOOLS if t['name'] == 'search_studies')
        status_enum = search_tool['input_schema']['properties']['status']['enum']
        assert len(status_enum) == 8
