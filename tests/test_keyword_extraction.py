"""Tests for basic keyword extraction from user queries.

Tests the extract_search_params_basic() function which parses
natural language queries into structured search parameters.
"""

import sys
import os

# Add project root to path so we can import from vercel_app
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'vercel_app'))

from api.shared import extract_search_params_basic


class TestConditionExtraction:
    """Tests for extracting disease/condition from queries."""

    def test_simple_cancer_type(self):
        result = extract_search_params_basic("breast cancer trials")
        assert result['condition'] is not None
        assert 'breast cancer' in result['condition'].lower()

    def test_complex_cancer_type(self):
        result = extract_search_params_basic("non-small cell lung cancer studies")
        assert result['condition'] is not None
        assert 'non-small cell lung cancer' in result['condition'].lower()

    def test_germ_cell_tumor(self):
        result = extract_search_params_basic("germ cell tumor trials")
        assert result['condition'] is not None
        assert 'germ cell' in result['condition'].lower()

    def test_metastatic_cancer(self):
        result = extract_search_params_basic("metastatic breast cancer trials")
        assert result['condition'] is not None
        assert 'metastatic' in result['condition'].lower()

    def test_diabetes_condition(self):
        result = extract_search_params_basic("type 2 diabetes studies")
        assert result['condition'] is not None
        assert 'diabetes' in result['condition'].lower()

    def test_alzheimers_condition(self):
        result = extract_search_params_basic("Alzheimer's disease studies in New York")
        assert result['condition'] is not None
        assert 'alzheimer' in result['condition'].lower()

    def test_bladder_cancer(self):
        result = extract_search_params_basic("bladder cancer trials")
        assert result['condition'] is not None
        assert 'bladder cancer' in result['condition'].lower()

    def test_melanoma(self):
        result = extract_search_params_basic("melanoma clinical trials")
        assert result['condition'] is not None
        assert 'melanoma' in result['condition'].lower()


class TestInterventionExtraction:
    """Tests for extracting drug/treatment from queries."""

    def test_immunotherapy(self):
        result = extract_search_params_basic("immunotherapy trials for melanoma")
        assert result['intervention'] is not None
        assert 'immunotherapy' in result['intervention'].lower()

    def test_car_t_therapy(self):
        result = extract_search_params_basic("CAR-T cell therapy studies")
        assert result['intervention'] is not None
        assert 'car-t' in result['intervention'].lower() or 'car' in result['intervention'].lower()

    def test_checkpoint_inhibitor(self):
        result = extract_search_params_basic("checkpoint inhibitor trials for melanoma")
        assert result['intervention'] is not None
        assert 'checkpoint inhibitor' in result['intervention'].lower()

    def test_cancer_vaccine(self):
        result = extract_search_params_basic("personalized cancer vaccine trials")
        assert result['intervention'] is not None
        assert 'vaccine' in result['intervention'].lower()

    def test_chemotherapy(self):
        result = extract_search_params_basic("chemotherapy trials for pancreatic cancer")
        assert result['intervention'] is not None
        assert 'chemotherapy' in result['intervention'].lower()

    def test_gene_therapy(self):
        result = extract_search_params_basic("gene therapy studies")
        assert result['intervention'] is not None
        assert 'gene therapy' in result['intervention'].lower()


class TestLocationExtraction:
    """Tests for extracting geographic location from queries."""

    def test_state_extraction(self):
        result = extract_search_params_basic("cancer trials in California")
        assert result['location'] is not None
        assert 'California' in result['location']

    def test_city_extraction(self):
        result = extract_search_params_basic("trials in Boston")
        assert result['location'] is not None
        assert 'Boston' in result['location']

    def test_new_york_extraction(self):
        result = extract_search_params_basic("Alzheimer's disease studies in New York")
        assert result['location'] is not None
        assert 'New York' in result['location']

    def test_texas_extraction(self):
        result = extract_search_params_basic("trials in Texas")
        assert result['location'] is not None
        assert 'Texas' in result['location']

    def test_no_location(self):
        result = extract_search_params_basic("breast cancer trials")
        assert result['location'] is None


class TestStatusExtraction:
    """Tests for extracting trial status from queries."""

    def test_recruiting_status(self):
        result = extract_search_params_basic("recruiting breast cancer trials")
        assert result['status'] == 'RECRUITING'

    def test_completed_status(self):
        result = extract_search_params_basic("completed diabetes studies")
        assert result['status'] == 'COMPLETED'

    def test_active_status(self):
        result = extract_search_params_basic("active lung cancer trials")
        assert result['status'] == 'ACTIVE_NOT_RECRUITING'

    def test_no_status(self):
        result = extract_search_params_basic("breast cancer trials")
        assert result['status'] is None


class TestCombinedQueries:
    """Tests for queries with multiple parameter types."""

    def test_condition_plus_location(self):
        result = extract_search_params_basic("breast cancer trials in California")
        assert result['condition'] is not None
        assert result['location'] is not None
        assert 'breast cancer' in result['condition'].lower()
        assert 'California' in result['location']

    def test_condition_plus_intervention_plus_status(self):
        result = extract_search_params_basic("recruiting immunotherapy trials for melanoma")
        assert result['condition'] is not None
        assert result['intervention'] is not None
        assert result['status'] == 'RECRUITING'

    def test_phase_in_query(self):
        result = extract_search_params_basic("Phase 3 cancer trials in California")
        assert result['condition'] is not None
        assert result['location'] is not None

    def test_full_complex_query(self):
        result = extract_search_params_basic("recruiting immunotherapy trials for lung cancer in New York")
        assert result['condition'] is not None
        assert result['intervention'] is not None
        assert result['location'] is not None
        assert result['status'] == 'RECRUITING'


class TestEdgeCases:
    """Tests for edge cases and fallback behavior."""

    def test_empty_query(self):
        result = extract_search_params_basic("")
        # Should return a dict with all None values
        assert isinstance(result, dict)
        assert 'condition' in result

    def test_gibberish_query(self):
        result = extract_search_params_basic("xyzzy foobar blah")
        # Should still return valid dict, probably with condition as fallback
        assert isinstance(result, dict)

    def test_only_filler_words(self):
        result = extract_search_params_basic("find me all the clinical trials")
        assert isinstance(result, dict)

    def test_returns_all_four_keys(self):
        result = extract_search_params_basic("any query")
        assert 'condition' in result
        assert 'intervention' in result
        assert 'location' in result
        assert 'status' in result

    def test_returns_broad_query_key(self):
        result = extract_search_params_basic("any query")
        assert 'broad_query' in result


class TestBroadnessDetection:
    """Tests for broad query detection."""

    def test_cancer_alone_is_broad(self):
        result = extract_search_params_basic("cancer")
        assert result['broad_query'] is True

    def test_trials_alone_is_not_broad(self):
        """'trials' is a filler word, so condition will be None — not flagged as broad."""
        result = extract_search_params_basic("trials")
        assert result['broad_query'] is False

    def test_disease_alone_is_broad(self):
        result = extract_search_params_basic("disease")
        assert result['broad_query'] is True

    def test_specific_cancer_is_not_broad(self):
        result = extract_search_params_basic("breast cancer trials")
        assert result['broad_query'] is False

    def test_cancer_with_location_is_not_broad(self):
        result = extract_search_params_basic("cancer trials in Boston")
        assert result['broad_query'] is False

    def test_cancer_with_status_is_not_broad(self):
        result = extract_search_params_basic("recruiting cancer trials")
        assert result['broad_query'] is False

    def test_cancer_with_intervention_is_not_broad(self):
        result = extract_search_params_basic("immunotherapy trials")
        assert result['broad_query'] is False

    def test_specific_condition_not_broad(self):
        result = extract_search_params_basic("non-small cell lung cancer")
        assert result['broad_query'] is False
