"""Tests for parsing study data from ClinicalTrials.gov API responses.

Tests the extract_study_summary() function and related data parsing logic.
"""

import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'vercel_app'))

from api.shared import extract_study_summary


class TestExtractStudySummary:
    """Tests for extract_study_summary() with various input shapes."""

    def test_full_study_extraction(self, sample_study_raw, sample_study_summary):
        """Test with a complete study object — all fields present."""
        result = extract_study_summary(sample_study_raw)
        assert result['nct_id'] == sample_study_summary['nct_id']
        assert result['status'] == sample_study_summary['status']
        assert result['phase'] == sample_study_summary['phase']
        assert result['enrollment'] == sample_study_summary['enrollment']
        assert 'Non-Small Cell Lung Cancer' in result['conditions']
        assert 'Drug X' in result['interventions']
        assert result['summary'] != ''

    def test_url_construction(self, sample_study_raw):
        result = extract_study_summary(sample_study_raw)
        assert result['url'] == 'https://clinicaltrials.gov/study/NCT12345678'

    def test_official_title_preferred_over_brief(self, sample_study_raw):
        """officialTitle should be used when available."""
        result = extract_study_summary(sample_study_raw)
        assert 'Phase 3 Randomized' in result['title']

    def test_brief_title_fallback(self):
        """When officialTitle is missing, briefTitle should be used."""
        study = {
            "protocolSection": {
                "identificationModule": {
                    "nctId": "NCT99999999",
                    "briefTitle": "A Brief Title Study"
                },
                "statusModule": {"overallStatus": "COMPLETED"},
                "designModule": {}
            }
        }
        result = extract_study_summary(study)
        assert result['title'] == 'A Brief Title Study'

    def test_no_title_fallback(self):
        """When neither title exists, should default to 'No title'."""
        study = {
            "protocolSection": {
                "identificationModule": {"nctId": "NCT00000002"},
                "statusModule": {},
                "designModule": {}
            }
        }
        result = extract_study_summary(study)
        assert result['title'] == 'No title'

    def test_minimal_study(self, sample_study_minimal):
        """Test with minimal study data — many fields missing."""
        result = extract_study_summary(sample_study_minimal)
        assert result['nct_id'] == 'NCT00000001'
        assert result['title'] == 'Minimal Study'
        assert result['status'] == 'Unknown'
        assert result['phase'] == 'N/A'
        assert result['enrollment'] is None
        assert result['conditions'] == 'N/A'
        assert result['interventions'] == 'N/A'
        assert result['summary'] == ''

    def test_empty_study(self, sample_study_no_protocol):
        """Test with completely empty study — should not crash."""
        result = extract_study_summary(sample_study_no_protocol)
        assert result['nct_id'] is None
        assert result['url'] is None
        assert result['status'] == 'Unknown'
        assert result['phase'] == 'N/A'

    def test_interventions_filter_null_names(self):
        """Interventions with null names should be filtered out."""
        study = {
            "protocolSection": {
                "identificationModule": {"nctId": "NCT00000003"},
                "statusModule": {},
                "designModule": {},
                "armsInterventionsModule": {
                    "interventions": [
                        {"name": "Drug A", "type": "DRUG"},
                        {"name": None, "type": "DRUG"},
                        {"type": "PROCEDURE"},
                        {"name": "Procedure B", "type": "PROCEDURE"}
                    ]
                }
            }
        }
        result = extract_study_summary(study)
        assert result['interventions'] == 'Drug A, Procedure B'

    def test_multiple_phases(self):
        """Test study with multiple phases."""
        study = {
            "protocolSection": {
                "identificationModule": {"nctId": "NCT00000004"},
                "statusModule": {},
                "designModule": {"phases": ["PHASE1", "PHASE2"]}
            }
        }
        result = extract_study_summary(study)
        assert result['phase'] == 'PHASE1, PHASE2'

    def test_multiple_conditions(self):
        """Test study with multiple conditions."""
        study = {
            "protocolSection": {
                "identificationModule": {"nctId": "NCT00000005"},
                "statusModule": {},
                "designModule": {},
                "conditionsModule": {
                    "conditions": ["Breast Cancer", "HER2 Positive", "Metastatic Disease"]
                }
            }
        }
        result = extract_study_summary(study)
        assert 'Breast Cancer' in result['conditions']
        assert 'HER2 Positive' in result['conditions']
        assert 'Metastatic Disease' in result['conditions']

    def test_last_update_date(self, sample_study_raw):
        result = extract_study_summary(sample_study_raw)
        assert result['last_update'] == '2025-01-15'

    def test_last_update_missing(self, sample_study_minimal):
        result = extract_study_summary(sample_study_minimal)
        assert result['last_update'] is None

    # --- New enriched fields ---

    def test_sponsor_extraction(self, sample_study_raw):
        result = extract_study_summary(sample_study_raw)
        assert result['sponsor'] == 'Pharma Corp'

    def test_sponsor_missing(self, sample_study_minimal):
        result = extract_study_summary(sample_study_minimal)
        assert result['sponsor'] == ''

    def test_start_date_extraction(self, sample_study_raw):
        result = extract_study_summary(sample_study_raw)
        assert result['start_date'] == '2024-06-01'

    def test_completion_date_extraction(self, sample_study_raw):
        result = extract_study_summary(sample_study_raw)
        assert result['completion_date'] == '2027-12-31'

    def test_dates_missing(self, sample_study_minimal):
        result = extract_study_summary(sample_study_minimal)
        assert result['start_date'] == ''
        assert result['completion_date'] == ''

    def test_enrollment_type(self, sample_study_raw):
        result = extract_study_summary(sample_study_raw)
        assert result['enrollment_type'] == 'ESTIMATED'

    def test_enrollment_type_missing(self, sample_study_minimal):
        result = extract_study_summary(sample_study_minimal)
        assert result['enrollment_type'] == ''

    def test_location_count(self, sample_study_raw):
        result = extract_study_summary(sample_study_raw)
        assert result['location_count'] == 2

    def test_location_count_zero(self, sample_study_minimal):
        result = extract_study_summary(sample_study_minimal)
        assert result['location_count'] == 0

    def test_location_summary(self, sample_study_raw):
        result = extract_study_summary(sample_study_raw)
        assert result['location_summary'] == 'New York, New York + 1 more site'

    def test_location_summary_empty(self, sample_study_minimal):
        result = extract_study_summary(sample_study_minimal)
        assert result['location_summary'] == ''

    def test_location_summary_single_site(self):
        """Single location should show just the city, not '+ 0 more'."""
        study = {
            "protocolSection": {
                "identificationModule": {"nctId": "NCT00000006"},
                "statusModule": {},
                "designModule": {},
                "contactsLocationsModule": {
                    "locations": [
                        {"facility": "Test Hospital", "city": "Boston", "state": "Massachusetts"}
                    ]
                }
            }
        }
        result = extract_study_summary(study)
        assert result['location_summary'] == 'Boston, Massachusetts'
        assert result['location_count'] == 1
