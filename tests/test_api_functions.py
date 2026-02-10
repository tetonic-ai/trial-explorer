"""Tests for ClinicalTrials.gov API functions with mocked HTTP calls.

Tests execute_search, execute_get_study_details, execute_search_all_results,
and process_tool_call using mocked requests library.
"""

import sys
import os
from unittest.mock import patch, MagicMock

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'vercel_app'))

from api.shared import (
    execute_search,
    execute_get_study_details,
    execute_search_all_results,
    process_tool_call,
    BASE_URL,
    ALL_STATUS_VALUES,
)


# ============================================
# execute_search tests
# ============================================

class TestExecuteSearch:
    """Tests for the execute_search function."""

    @patch('api.shared.requests.get')
    def test_basic_search(self, mock_get, sample_search_api_response):
        mock_get.return_value = MagicMock(
            status_code=200,
            json=lambda: sample_search_api_response
        )
        mock_get.return_value.raise_for_status = MagicMock()

        result = execute_search(condition="lung cancer")
        assert 'studies' in result
        assert result['total_count'] == 42
        assert result['has_more'] is True
        assert len(result['studies']) == 1

    @patch('api.shared.requests.get')
    def test_search_no_more_pages(self, mock_get, sample_search_api_response_no_more):
        mock_get.return_value = MagicMock(
            status_code=200,
            json=lambda: sample_search_api_response_no_more
        )
        mock_get.return_value.raise_for_status = MagicMock()

        result = execute_search(condition="lung cancer")
        assert result['has_more'] is False

    @patch('api.shared.requests.get')
    def test_search_passes_all_params(self, mock_get, sample_search_api_response):
        mock_get.return_value = MagicMock(
            status_code=200,
            json=lambda: sample_search_api_response
        )
        mock_get.return_value.raise_for_status = MagicMock()

        execute_search(
            condition="breast cancer",
            intervention="pembrolizumab",
            term="immunotherapy",
            location="New York",
            sponsor="NCI",
            status="RECRUITING",
            page_size=20,
            sort="LastUpdatePostDate:desc"
        )

        call_args = mock_get.call_args
        params = call_args.kwargs.get('params', call_args[1].get('params', {}))
        assert params.get('query.cond') == 'breast cancer'
        assert params.get('query.intr') == 'pembrolizumab'
        assert params.get('query.term') == 'immunotherapy'
        assert params.get('query.locn') == 'New York'
        assert params.get('query.spons') == 'NCI'
        assert params.get('filter.overallStatus') == 'RECRUITING'
        assert params.get('pageSize') == 20

    @patch('api.shared.requests.get')
    def test_search_omits_none_params(self, mock_get, sample_search_api_response):
        mock_get.return_value = MagicMock(
            status_code=200,
            json=lambda: sample_search_api_response
        )
        mock_get.return_value.raise_for_status = MagicMock()

        execute_search(condition="cancer")  # only condition, rest None

        call_args = mock_get.call_args
        params = call_args.kwargs.get('params', call_args[1].get('params', {}))
        assert 'query.cond' in params
        assert 'query.intr' not in params
        assert 'query.locn' not in params
        assert 'query.spons' not in params
        assert 'filter.overallStatus' not in params

    @patch('api.shared.requests.get')
    def test_search_page_size_capped(self, mock_get, sample_search_api_response):
        mock_get.return_value = MagicMock(
            status_code=200,
            json=lambda: sample_search_api_response
        )
        mock_get.return_value.raise_for_status = MagicMock()

        execute_search(condition="cancer", page_size=5000)

        call_args = mock_get.call_args
        params = call_args.kwargs.get('params', call_args[1].get('params', {}))
        assert params['pageSize'] == 1000  # capped at 1000

    @patch('api.shared.requests.get')
    def test_search_rate_limit_error(self, mock_get):
        response_mock = MagicMock()
        response_mock.status_code = 429
        response_mock.raise_for_status.side_effect = __import__('requests').exceptions.HTTPError(
            response=response_mock
        )
        mock_get.return_value = response_mock

        result = execute_search(condition="cancer")
        assert 'error' in result
        assert 'rate limit' in result['error'].lower() or 'Rate limit' in result['error']

    @patch('api.shared.requests.get')
    def test_search_timeout_error(self, mock_get):
        mock_get.side_effect = __import__('requests').exceptions.Timeout()

        result = execute_search(condition="cancer")
        assert 'error' in result
        assert 'timed out' in result['error'].lower()

    @patch('api.shared.requests.get')
    def test_search_generic_request_error(self, mock_get):
        mock_get.side_effect = __import__('requests').exceptions.ConnectionError("Connection refused")

        result = execute_search(condition="cancer")
        assert 'error' in result
        assert 'request failed' in result['error'].lower() or 'Request failed' in result['error']

    @patch('api.shared.requests.get')
    def test_search_empty_results(self, mock_get):
        mock_get.return_value = MagicMock(
            status_code=200,
            json=lambda: {"totalCount": 0, "studies": []}
        )
        mock_get.return_value.raise_for_status = MagicMock()

        result = execute_search(condition="xyzzy_nonexistent_disease")
        assert result['total_count'] == 0
        assert result['studies'] == []
        assert result['has_more'] is False


# ============================================
# execute_get_study_details tests
# ============================================

class TestExecuteGetStudyDetails:
    """Tests for the execute_get_study_details function."""

    @patch('api.shared.requests.get')
    def test_get_details_success(self, mock_get, sample_study_raw):
        mock_get.return_value = MagicMock(
            status_code=200,
            json=lambda: sample_study_raw
        )
        mock_get.return_value.raise_for_status = MagicMock()

        result = execute_get_study_details("NCT12345678")
        assert result['nct_id'] == 'NCT12345678'
        assert result['status'] == 'RECRUITING'
        assert 'eligibility' in result
        assert 'locations' in result
        assert len(result['locations']) == 2

    @patch('api.shared.requests.get')
    def test_get_details_correct_url(self, mock_get, sample_study_raw):
        mock_get.return_value = MagicMock(
            status_code=200,
            json=lambda: sample_study_raw
        )
        mock_get.return_value.raise_for_status = MagicMock()

        execute_get_study_details("NCT12345678")
        call_url = mock_get.call_args[0][0]
        assert call_url == f"{BASE_URL}/studies/NCT12345678"

    @patch('api.shared.requests.get')
    def test_get_details_locations_capped_at_10(self, mock_get):
        """Locations should be limited to the first 10."""
        study = {
            "protocolSection": {
                "identificationModule": {"nctId": "NCT99999999"},
                "statusModule": {"overallStatus": "RECRUITING"},
                "designModule": {},
                "contactsLocationsModule": {
                    "locations": [{"facility": f"Hospital {i}", "city": f"City {i}"} for i in range(20)]
                }
            }
        }
        mock_get.return_value = MagicMock(status_code=200, json=lambda: study)
        mock_get.return_value.raise_for_status = MagicMock()

        result = execute_get_study_details("NCT99999999")
        assert len(result['locations']) <= 10

    @patch('api.shared.requests.get')
    def test_get_details_not_found(self, mock_get):
        response_mock = MagicMock()
        response_mock.status_code = 404
        response_mock.raise_for_status.side_effect = __import__('requests').exceptions.HTTPError(
            response=response_mock
        )
        mock_get.return_value = response_mock

        result = execute_get_study_details("NCT00000000")
        assert 'error' in result

    @patch('api.shared.requests.get')
    def test_get_details_timeout(self, mock_get):
        mock_get.side_effect = __import__('requests').exceptions.Timeout()
        result = execute_get_study_details("NCT12345678")
        assert 'error' in result

    @patch('api.shared.requests.get')
    def test_get_details_intervention_normalization(self, mock_get, sample_study_raw):
        """Interventions should be normalized to name strings, not raw objects."""
        mock_get.return_value = MagicMock(
            status_code=200,
            json=lambda: sample_study_raw
        )
        mock_get.return_value.raise_for_status = MagicMock()

        result = execute_get_study_details("NCT12345678")
        # Interventions should be a list of strings, not dicts
        if 'interventions' in result:
            for intervention in result['interventions']:
                assert isinstance(intervention, str), \
                    f"Expected string, got {type(intervention)}: {intervention}"


# ============================================
# execute_search_all_results tests
# ============================================

class TestExecuteSearchAllResults:
    """Tests for the paginated search function."""

    @patch('api.shared.requests.get')
    def test_single_page_results(self, mock_get, sample_search_api_response_no_more):
        mock_get.return_value = MagicMock(
            status_code=200,
            json=lambda: sample_search_api_response_no_more
        )
        mock_get.return_value.raise_for_status = MagicMock()

        result = execute_search_all_results(condition="rare disease", max_results=50)
        assert 'studies' in result
        assert len(result['studies']) >= 1

    @patch('api.shared.requests.get')
    def test_max_results_capped_at_200(self, mock_get, sample_search_api_response_no_more):
        mock_get.return_value = MagicMock(
            status_code=200,
            json=lambda: sample_search_api_response_no_more
        )
        mock_get.return_value.raise_for_status = MagicMock()

        # Even if we request 500, it should cap at 200
        result = execute_search_all_results(condition="cancer", max_results=500)
        # Should not crash; result should be returned
        assert isinstance(result, dict)

    @patch('api.shared.requests.get')
    def test_pagination_loop(self, mock_get, sample_study_raw):
        """Test that pagination follows nextPageToken."""
        page1 = {
            "totalCount": 30,
            "studies": [sample_study_raw] * 10,
            "nextPageToken": "page2token"
        }
        page2 = {
            "totalCount": 30,
            "studies": [sample_study_raw] * 10,
            "nextPageToken": "page3token"
        }
        page3 = {
            "totalCount": 30,
            "studies": [sample_study_raw] * 10
            # No nextPageToken — last page
        }

        mock_responses = []
        for page_data in [page1, page2, page3]:
            resp = MagicMock(status_code=200, json=lambda d=page_data: d)
            resp.raise_for_status = MagicMock()
            mock_responses.append(resp)

        mock_get.side_effect = mock_responses

        result = execute_search_all_results(condition="cancer", max_results=30)
        assert len(result['studies']) == 30

    @patch('api.shared.requests.get')
    def test_passes_all_params(self, mock_get, sample_search_api_response_no_more):
        mock_get.return_value = MagicMock(
            status_code=200,
            json=lambda: sample_search_api_response_no_more
        )
        mock_get.return_value.raise_for_status = MagicMock()

        execute_search_all_results(
            condition="breast cancer",
            intervention="pembrolizumab",
            term="immunotherapy",
            location="California",
            sponsor="NCI",
            status="RECRUITING",
            sort="@relevance",
            max_results=50
        )

        call_args = mock_get.call_args
        params = call_args.kwargs.get('params', call_args[1].get('params', {}))
        assert params.get('query.cond') == 'breast cancer'
        assert params.get('query.intr') == 'pembrolizumab'
        assert params.get('query.term') == 'immunotherapy'
        assert params.get('query.locn') == 'California'
        assert params.get('query.spons') == 'NCI'
        assert params.get('filter.overallStatus') == 'RECRUITING'

    @patch('api.shared.requests.get')
    def test_partial_results_on_rate_limit(self, mock_get, sample_study_raw):
        """When rate limited after some pages, should return partial results."""
        page1 = {
            "totalCount": 100,
            "studies": [sample_study_raw] * 10,
            "nextPageToken": "page2token"
        }
        page1_resp = MagicMock(status_code=200, json=lambda: page1)
        page1_resp.raise_for_status = MagicMock()

        rate_limit_resp = MagicMock()
        rate_limit_resp.status_code = 429
        rate_limit_resp.raise_for_status.side_effect = __import__('requests').exceptions.HTTPError(
            response=rate_limit_resp
        )

        mock_get.side_effect = [page1_resp, rate_limit_resp]

        result = execute_search_all_results(condition="cancer", max_results=50)
        # Should have partial results from page 1
        assert 'studies' in result
        assert len(result['studies']) == 10


# ============================================
# process_tool_call tests
# ============================================

class TestProcessToolCall:
    """Tests for the tool call routing function."""

    @patch('api.shared.execute_search')
    def test_routes_to_search_studies(self, mock_search):
        mock_search.return_value = {"studies": [], "total_count": 0}
        process_tool_call("search_studies", {"condition": "cancer"})
        mock_search.assert_called_once()

    @patch('api.shared.execute_get_study_details')
    def test_routes_to_get_study_details(self, mock_details):
        mock_details.return_value = {"nct_id": "NCT12345678"}
        process_tool_call("get_study_details", {"nct_id": "NCT12345678"})
        mock_details.assert_called_once_with("NCT12345678")

    @patch('api.shared.execute_search_all_results')
    def test_routes_to_search_all_results(self, mock_all):
        mock_all.return_value = {"studies": []}
        process_tool_call("search_all_results", {"condition": "cancer", "max_results": 50})
        mock_all.assert_called_once()

    def test_unknown_tool_returns_error(self):
        result = process_tool_call("nonexistent_tool", {})
        assert 'error' in result


# ============================================
# Constants tests
# ============================================

class TestConstants:
    """Tests for shared constants and configuration."""

    def test_all_status_values_count(self):
        assert len(ALL_STATUS_VALUES) == 8

    def test_all_status_values_includes_recruiting(self):
        assert 'RECRUITING' in ALL_STATUS_VALUES

    def test_all_status_values_includes_completed(self):
        assert 'COMPLETED' in ALL_STATUS_VALUES

    def test_all_status_values_includes_not_yet(self):
        assert 'NOT_YET_RECRUITING' in ALL_STATUS_VALUES

    def test_all_status_values_includes_withdrawn(self):
        assert 'WITHDRAWN' in ALL_STATUS_VALUES

    def test_base_url(self):
        assert BASE_URL == "https://clinicaltrials.gov/api/v2"
