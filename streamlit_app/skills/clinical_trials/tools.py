"""Tool definitions and executors for the clinical trials skill."""

from typing import Any, Dict, List, Optional

import requests

from skills.base import ToolDefinition

BASE_URL = "https://clinicaltrials.gov/api/v2"
REQUEST_TIMEOUT = 30

ALL_STATUS_VALUES = [
    "RECRUITING", "NOT_YET_RECRUITING", "ENROLLING_BY_INVITATION",
    "ACTIVE_NOT_RECRUITING", "SUSPENDED", "TERMINATED", "COMPLETED", "WITHDRAWN"
]


def extract_study_summary(study: Dict) -> Dict[str, Any]:
    """Extract key information from a study for quick overview."""
    protocol = study.get('protocolSection', {})
    identification = protocol.get('identificationModule', {})
    status_module = protocol.get('statusModule', {})
    design = protocol.get('designModule', {})
    conditions_module = protocol.get('conditionsModule', {})
    arms_module = protocol.get('armsInterventionsModule', {})

    nct_id = identification.get('nctId')

    interventions = [i.get('name') for i in arms_module.get('interventions', []) if i.get('name')]
    phases = design.get('phases', [])
    phase_str = ', '.join(phases) if phases else 'N/A'

    return {
        'nct_id': nct_id,
        'url': f"https://clinicaltrials.gov/study/{nct_id}" if nct_id else None,
        'title': identification.get('officialTitle') or identification.get('briefTitle'),
        'status': status_module.get('overallStatus'),
        'phase': phase_str,
        'enrollment': design.get('enrollmentInfo', {}).get('count'),
        'conditions': conditions_module.get('conditions', []),
        'interventions': interventions,
        'brief_summary': protocol.get('descriptionModule', {}).get('briefSummary'),
        'last_update': status_module.get('lastUpdatePostDateStruct', {}).get('date')
    }


def execute_search_studies(
    condition: Optional[str] = None,
    intervention: Optional[str] = None,
    term: Optional[str] = None,
    location: Optional[str] = None,
    sponsor: Optional[str] = None,
    status: Optional[str] = None,
    page_size: int = 10,
    sort: str = "LastUpdatePostDate:desc"
) -> Dict[str, Any]:
    """Execute the search_studies tool."""
    params = {}

    if condition:
        params['query.cond'] = condition
    if intervention:
        params['query.intr'] = intervention
    if term:
        params['query.term'] = term
    if location:
        params['query.locn'] = location
    if sponsor:
        params['query.spons'] = sponsor
    if status:
        params['filter.overallStatus'] = status

    params['sort'] = sort
    params['pageSize'] = min(page_size, 1000)
    params['format'] = 'json'

    try:
        response = requests.get(
            f"{BASE_URL}/studies",
            params=params,
            timeout=REQUEST_TIMEOUT
        )
        response.raise_for_status()
        data = response.json()

        studies = [extract_study_summary(s) for s in data.get('studies', [])]

        return {
            "total_count": data.get('totalCount', 0),
            "studies": studies,
            "has_more": 'nextPageToken' in data
        }
    except requests.exceptions.HTTPError as e:
        if e.response.status_code == 429:
            return {"error": "Rate limit exceeded. Please wait before making more requests."}
        return {"error": f"HTTP error: {e.response.status_code}"}
    except requests.exceptions.Timeout:
        return {"error": "Request timed out. Please try again."}
    except requests.exceptions.RequestException as e:
        return {"error": f"Request failed: {str(e)}"}


def execute_get_study_details(nct_id: str) -> Dict[str, Any]:
    """Execute the get_study_details tool."""
    try:
        response = requests.get(
            f"{BASE_URL}/studies/{nct_id}",
            timeout=REQUEST_TIMEOUT
        )
        response.raise_for_status()
        study = response.json()

        protocol = study.get('protocolSection', {})
        identification = protocol.get('identificationModule', {})
        status_module = protocol.get('statusModule', {})
        design = protocol.get('designModule', {})
        description = protocol.get('descriptionModule', {})
        eligibility = protocol.get('eligibilityModule', {})
        conditions_module = protocol.get('conditionsModule', {})
        arms_module = protocol.get('armsInterventionsModule', {})
        contacts_module = protocol.get('contactsLocationsModule', {})
        sponsors_module = protocol.get('sponsorCollaboratorsModule', {})

        locations = []
        for loc in contacts_module.get('locations', [])[:10]:
            locations.append({
                'facility': loc.get('facility'),
                'city': loc.get('city'),
                'state': loc.get('state'),
                'country': loc.get('country'),
                'status': loc.get('status')
            })

        # Normalize interventions to name strings (consistent with extract_study_summary)
        intervention_names = [i.get('name') for i in arms_module.get('interventions', []) if i.get('name')]
        phases = design.get('phases', [])

        return {
            "nct_id": nct_id,
            "url": f"https://clinicaltrials.gov/study/{nct_id}",
            "title": identification.get('officialTitle') or identification.get('briefTitle'),
            "status": status_module.get('overallStatus'),
            "phase": ', '.join(phases) if phases else 'N/A',
            "enrollment": design.get('enrollmentInfo', {}),
            "brief_summary": description.get('briefSummary'),
            "detailed_description": description.get('detailedDescription'),
            "eligibility": {
                "criteria": eligibility.get('eligibilityCriteria'),
                "gender": eligibility.get('sex'),
                "min_age": eligibility.get('minimumAge'),
                "max_age": eligibility.get('maximumAge'),
                "healthy_volunteers": eligibility.get('healthyVolunteers')
            },
            "conditions": conditions_module.get('conditions', []),
            "interventions": intervention_names,
            "interventions_detail": arms_module.get('interventions', []),
            "locations": locations,
            "total_locations": len(contacts_module.get('locations', [])),
            "sponsors": sponsors_module,
            "last_update": status_module.get('lastUpdatePostDateStruct', {})
        }
    except requests.exceptions.HTTPError as e:
        if e.response.status_code == 404:
            return {"error": f"Trial {nct_id} not found"}
        return {"error": f"HTTP error: {e.response.status_code}"}
    except requests.exceptions.Timeout:
        return {"error": "Request timed out. Please try again."}
    except requests.exceptions.RequestException as e:
        return {"error": f"Request failed: {str(e)}"}


def execute_search_all_results(
    condition: Optional[str] = None,
    intervention: Optional[str] = None,
    term: Optional[str] = None,
    location: Optional[str] = None,
    sponsor: Optional[str] = None,
    status: Optional[str] = None,
    sort: str = "LastUpdatePostDate:desc",
    max_results: int = 50
) -> Dict[str, Any]:
    """Execute the search_all_results tool with pagination."""
    all_studies = []
    page_token = None
    max_results = min(max_results, 200)

    while len(all_studies) < max_results:
        params = {
            'pageSize': min(100, max_results - len(all_studies)),
            'format': 'json',
            'sort': sort
        }
        if condition:
            params['query.cond'] = condition
        if intervention:
            params['query.intr'] = intervention
        if term:
            params['query.term'] = term
        if location:
            params['query.locn'] = location
        if sponsor:
            params['query.spons'] = sponsor
        if status:
            params['filter.overallStatus'] = status
        if page_token:
            params['pageToken'] = page_token

        try:
            response = requests.get(
                f"{BASE_URL}/studies",
                params=params,
                timeout=60
            )
            response.raise_for_status()
            data = response.json()

            for study in data.get('studies', []):
                all_studies.append(extract_study_summary(study))

            page_token = data.get('nextPageToken')
            if not page_token:
                break

        except requests.exceptions.HTTPError as e:
            if e.response.status_code == 429:
                return {
                    "error": "Rate limit exceeded",
                    "partial_results": all_studies,
                    "total_retrieved": len(all_studies),
                    "studies": all_studies
                }
            return {"error": f"HTTP error: {e.response.status_code}", "partial_results": all_studies, "studies": all_studies}
        except Exception as e:
            return {"error": str(e), "partial_results": all_studies, "studies": all_studies}

    return {
        "total_retrieved": len(all_studies),
        "studies": all_studies[:max_results]
    }


def search_studies_tool() -> ToolDefinition:
    """Define the search_studies tool."""
    return ToolDefinition(
        name="search_studies",
        description="Search for clinical trials using various filters including condition, intervention, location, sponsor, and status. Returns paginated results with trial summaries.",
        input_schema={
            "type": "object",
            "properties": {
                "condition": {
                    "type": "string",
                    "description": "Disease or condition to search for (e.g., 'lung cancer', 'diabetes', 'breast cancer')"
                },
                "intervention": {
                    "type": "string",
                    "description": "Treatment or intervention to search for (e.g., 'Pembrolizumab', 'immunotherapy', 'radiation')"
                },
                "term": {
                    "type": "string",
                    "description": "General search term for full-text search across all fields. Use when query doesn't fit specific fields like condition or intervention."
                },
                "location": {
                    "type": "string",
                    "description": "Geographic location (e.g., 'New York', 'California', 'Texas')"
                },
                "sponsor": {
                    "type": "string",
                    "description": "Sponsor or collaborator name (e.g., 'National Cancer Institute', 'Pfizer')"
                },
                "status": {
                    "type": "string",
                    "enum": ALL_STATUS_VALUES,
                    "description": "Study status filter. RECRUITING means currently accepting participants."
                },
                "page_size": {
                    "type": "integer",
                    "description": "Number of results to return (default: 10, max: 100)",
                    "default": 10
                },
                "sort": {
                    "type": "string",
                    "description": "Sort order (default: 'LastUpdatePostDate:desc')",
                    "default": "LastUpdatePostDate:desc"
                }
            },
            "required": []
        },
        executor=execute_search_studies
    )


def get_study_details_tool() -> ToolDefinition:
    """Define the get_study_details tool."""
    return ToolDefinition(
        name="get_study_details",
        description="Retrieve detailed information about a specific clinical trial by its NCT ID. Returns comprehensive information including eligibility criteria, locations, interventions, and sponsors.",
        input_schema={
            "type": "object",
            "properties": {
                "nct_id": {
                    "type": "string",
                    "description": "The NCT ID of the trial (e.g., 'NCT04852770')"
                }
            },
            "required": ["nct_id"]
        },
        executor=execute_get_study_details
    )


def search_all_results_tool() -> ToolDefinition:
    """Define the search_all_results tool."""
    return ToolDefinition(
        name="search_all_results",
        description="Search for clinical trials and retrieve multiple pages of results with automatic pagination. Use this when you need more comprehensive results. Limited to 200 results maximum to respect rate limits.",
        input_schema={
            "type": "object",
            "properties": {
                "condition": {
                    "type": "string",
                    "description": "Disease or condition to search for"
                },
                "intervention": {
                    "type": "string",
                    "description": "Treatment or intervention to search for"
                },
                "term": {
                    "type": "string",
                    "description": "General search term for full-text search across all fields."
                },
                "location": {
                    "type": "string",
                    "description": "Geographic location (e.g., 'New York', 'California')"
                },
                "sponsor": {
                    "type": "string",
                    "description": "Sponsor or collaborator name"
                },
                "status": {
                    "type": "string",
                    "enum": ALL_STATUS_VALUES,
                    "description": "Study status filter"
                },
                "sort": {
                    "type": "string",
                    "description": "Sort order (default: 'LastUpdatePostDate:desc')",
                    "default": "LastUpdatePostDate:desc"
                },
                "max_results": {
                    "type": "integer",
                    "description": "Maximum number of results to retrieve (default: 50, max: 200)",
                    "default": 50
                }
            },
            "required": []
        },
        executor=execute_search_all_results
    )
