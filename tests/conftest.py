"""Shared test fixtures and mock data for Clinical Trials Explorer tests."""

import pytest


# ============================================
# Sample ClinicalTrials.gov API Response Data
# ============================================

@pytest.fixture
def sample_study_raw():
    """A realistic raw study object from the ClinicalTrials.gov API."""
    return {
        "protocolSection": {
            "identificationModule": {
                "nctId": "NCT12345678",
                "briefTitle": "A Study of Drug X in Lung Cancer",
                "officialTitle": "A Phase 3 Randomized Study of Drug X vs Placebo in Advanced Non-Small Cell Lung Cancer"
            },
            "statusModule": {
                "overallStatus": "RECRUITING",
                "lastUpdatePostDateStruct": {"date": "2025-01-15"},
                "startDateStruct": {"date": "2024-06-01"},
                "completionDateStruct": {"date": "2027-12-31"}
            },
            "designModule": {
                "phases": ["PHASE3"],
                "enrollmentInfo": {"count": 500, "type": "ESTIMATED"}
            },
            "descriptionModule": {
                "briefSummary": "This study evaluates Drug X in patients with advanced NSCLC."
            },
            "conditionsModule": {
                "conditions": ["Non-Small Cell Lung Cancer", "NSCLC"]
            },
            "armsInterventionsModule": {
                "interventions": [
                    {"name": "Drug X", "type": "DRUG", "description": "Experimental drug"},
                    {"name": "Placebo", "type": "DRUG", "description": "Matching placebo"}
                ]
            },
            "eligibilityModule": {
                "eligibilityCriteria": "Inclusion: Age >= 18, ECOG 0-1\nExclusion: Prior immunotherapy",
                "sex": "ALL",
                "minimumAge": "18 Years",
                "maximumAge": "85 Years"
            },
            "contactsLocationsModule": {
                "locations": [
                    {
                        "facility": "Memorial Hospital",
                        "city": "New York",
                        "state": "New York",
                        "country": "United States",
                        "status": "RECRUITING"
                    },
                    {
                        "facility": "City Medical Center",
                        "city": "Boston",
                        "state": "Massachusetts",
                        "country": "United States",
                        "status": "RECRUITING"
                    }
                ]
            },
            "sponsorCollaboratorsModule": {
                "leadSponsor": {"name": "Pharma Corp", "class": "INDUSTRY"},
                "collaborators": [{"name": "National Cancer Institute", "class": "NIH"}]
            }
        }
    }


@pytest.fixture
def sample_study_minimal():
    """A study with minimal/missing fields to test defensive parsing."""
    return {
        "protocolSection": {
            "identificationModule": {
                "nctId": "NCT00000001",
                "briefTitle": "Minimal Study"
            },
            "statusModule": {},
            "designModule": {}
        }
    }


@pytest.fixture
def sample_study_no_protocol():
    """A study with no protocolSection at all."""
    return {}


@pytest.fixture
def sample_search_api_response(sample_study_raw):
    """A realistic search API response from ClinicalTrials.gov."""
    return {
        "totalCount": 42,
        "studies": [sample_study_raw],
        "nextPageToken": "abc123token"
    }


@pytest.fixture
def sample_search_api_response_no_more(sample_study_raw):
    """A search API response with no more pages."""
    return {
        "totalCount": 1,
        "studies": [sample_study_raw]
    }


@pytest.fixture
def sample_study_summary():
    """Expected output of extract_study_summary for sample_study_raw."""
    return {
        "nct_id": "NCT12345678",
        "url": "https://clinicaltrials.gov/study/NCT12345678",
        "title": "A Phase 3 Randomized Study of Drug X vs Placebo in Advanced Non-Small Cell Lung Cancer",
        "status": "RECRUITING",
        "phase": "PHASE3",
        "enrollment": 500,
        "enrollment_type": "ESTIMATED",
        "conditions": "Non-Small Cell Lung Cancer, NSCLC",
        "interventions": "Drug X, Placebo",
        "summary": "This study evaluates Drug X in patients with advanced NSCLC.",
        "last_update": "2025-01-15",
        "sponsor": "Pharma Corp",
        "start_date": "2024-06-01",
        "completion_date": "2027-12-31",
        "location_count": 2,
        "location_summary": "New York, New York + 1 more site",
    }


@pytest.fixture
def sample_comparison_json():
    """Sample Claude comparison output (JSON format)."""
    return {
        "comparison_table": [
            {"field": "Status", "values": ["RECRUITING", "ACTIVE_NOT_RECRUITING"]},
            {"field": "Phase", "values": ["Phase 3", "Phase 2"]},
            {"field": "Conditions", "values": ["Lung Cancer", "Breast Cancer"]},
            {"field": "Enrollment", "values": [500, 200]}
        ],
        "narrative": "Trial A is a larger phase 3 study while Trial B is a smaller phase 2."
    }
