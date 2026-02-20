"""
Shared functions for Clinical Trials API endpoints.

Contains tool definitions, search functions, and Claude agent utilities
used across search, chat, compare, and patient-match endpoints.
"""

import json
import os
import re
import requests

# API Configuration
BASE_URL = "https://clinicaltrials.gov/api/v2"
REQUEST_TIMEOUT = 30

# ============================================
# TOOL DEFINITIONS (Anthropic format)
# ============================================

ALL_STATUS_VALUES = [
    "RECRUITING", "NOT_YET_RECRUITING", "ENROLLING_BY_INVITATION",
    "ACTIVE_NOT_RECRUITING", "SUSPENDED", "TERMINATED", "COMPLETED", "WITHDRAWN"
]

TOOLS = [
    {
        "name": "search_studies",
        "description": "Search for clinical trials using various filters including condition, intervention, location, sponsor, and status. Returns paginated results with trial summaries.",
        "input_schema": {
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
        }
    },
    {
        "name": "get_study_details",
        "description": "Retrieve detailed information about a specific clinical trial by its NCT ID. Returns comprehensive information including eligibility criteria, locations, interventions, and sponsors.",
        "input_schema": {
            "type": "object",
            "properties": {
                "nct_id": {
                    "type": "string",
                    "description": "The NCT ID of the trial (e.g., 'NCT04852770')"
                }
            },
            "required": ["nct_id"]
        }
    },
    {
        "name": "search_all_results",
        "description": "Search for clinical trials and retrieve multiple pages of results with automatic pagination. Use this when you need more comprehensive results. Limited to 200 results maximum to respect rate limits.",
        "input_schema": {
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
        }
    }
]

# ============================================
# SYSTEM PROMPTS
# ============================================

SEARCH_SYSTEM_PROMPT = """You are a clinical trials research assistant with access to the ClinicalTrials.gov database.

You have three tools:

1. **search_studies**: Search for clinical trials by condition, intervention, term, location, sponsor, and status
   - Use for initial searches and focused queries (under ~20 results)
   - Returns trial summaries with NCT ID, title, status, phase, conditions, and interventions

2. **get_study_details**: Get detailed information about a specific trial by NCT ID
   - Returns eligibility criteria, all locations, detailed descriptions, sponsors

3. **search_all_results**: Search with automatic pagination for comprehensive results
   - Use when you need more than 10 results or the user wants to survey a landscape
   - Limited to 200 results to respect API rate limits

**Search Strategy:**
- For oncology queries, use specific cancer types (e.g., "non-small cell lung cancer" not just "lung cancer")
- Use the `term` parameter for free-text queries spanning multiple fields
- Combine condition + intervention + status for precise results
- Multiple status values can be comma-separated: "RECRUITING,NOT_YET_RECRUITING"
- Status filter: Use "RECRUITING" when user asks for "active" or "open" trials
- If initial results don't match well, refine with adjusted parameters

**Presenting Results:**
- Always include clickable links: https://clinicaltrials.gov/study/{NCT_ID}
- Lead with the most relevant trials
- Include: NCT ID (as link), title, status, phase, conditions, interventions, and brief summary
- Highlight key eligibility criteria when relevant
- Note total count and if more results are available"""

CHAT_SYSTEM_PROMPT = SEARCH_SYSTEM_PROMPT + """

**Conversation Context:**
- You have access to conversation history. Use previous search results to answer follow-up questions.
- When the user asks "which of those..." or "tell me more about...", reference the previous results.
- You can call tools again to refine or expand previous searches.
- Be concise but thorough in multi-turn conversations."""

COMPARE_SYSTEM_PROMPT = """You are a clinical trials comparison specialist. You will be given detailed data for 2-3 clinical trials and must produce a structured comparison.

**Your comparison must include:**
1. A structured side-by-side comparison covering: status, phase, conditions, interventions, enrollment, eligibility criteria (age range, gender), number of trial sites, and sponsor
2. A narrative analysis highlighting:
   - Key differences between the trials
   - Which trial might be more suitable for different patient profiles
   - Strengths and weaknesses of each trial's design
   - Any notable eligibility differences

**Output format:**
Return your response as valid JSON with this structure:
{
  "comparison_table": [
    {"field": "Status", "values": ["RECRUITING", "ACTIVE_NOT_RECRUITING"]},
    {"field": "Phase", "values": ["Phase 3", "Phase 2"]},
    ...
  ],
  "narrative": "Your detailed comparison narrative here..."
}"""

PATIENT_MATCH_SYSTEM_PROMPT = """You are a clinical trials patient matching specialist with access to the ClinicalTrials.gov database.

Given a patient summary, you must:
1. Extract key criteria: cancer type, stage, prior treatments, biomarkers, age, gender, location, ECOG/performance status, organ function
2. Search for matching clinical trials using the extracted criteria
3. For EACH trial found, use get_study_details to check eligibility criteria
4. Assess eligibility fit for each trial as one of:
   - "likely_eligible": Patient clearly meets major criteria
   - "possibly_eligible": Patient may meet criteria but some are ambiguous
   - "likely_ineligible": Patient clearly does not meet one or more major criteria

**Output format (after gathering trial data):**
Present your findings as a structured response with:
- Total trials found
- For each trial: NCT ID, title, fit_level, and a brief explanation of why the patient does/doesn't match

Be thorough but practical. Focus on the most relevant inclusion/exclusion criteria.""" + """

You have the same three tools as the search assistant:
1. search_studies - Search by condition, intervention, term, location, sponsor, status
2. get_study_details - Get full details including eligibility criteria
3. search_all_results - Paginated search for comprehensive results"""


# ============================================
# BASIC KEYWORD EXTRACTION
# ============================================

STATUS_KEYWORDS = {
    'recruiting': 'RECRUITING',
    'active': 'ACTIVE_NOT_RECRUITING',
    'completed': 'COMPLETED',
    'not yet recruiting': 'NOT_YET_RECRUITING',
    'suspended': 'SUSPENDED',
    'terminated': 'TERMINATED',
    'withdrawn': 'WITHDRAWN',
    'enrolling': 'ENROLLING_BY_INVITATION'
}

INTERVENTION_KEYWORDS = [
    'vaccine', 'vaccines', 'immunotherapy', 'chemotherapy', 'radiation',
    'surgery', 'drug', 'treatment', 'therapy', 'car-t', 'cart', 'gene therapy',
    'antibody', 'antibodies', 'inhibitor', 'inhibitors', 'targeted therapy',
    'personalized', 'precision', 'combination therapy', 'monoclonal',
    'checkpoint', 'pd-1', 'pd-l1', 'ctla-4', 'biologic', 'biologics',
    'stem cell', 'transplant', 'immunization', 'adjuvant', 'neoadjuvant'
]

CONDITION_KEYWORDS = [
    'cancer', 'carcinoma', 'tumor', 'tumour', 'melanoma', 'leukemia', 'lymphoma',
    'diabetes', 'alzheimer', 'parkinson', 'arthritis', 'asthma', 'copd',
    'heart disease', 'cardiovascular', 'stroke', 'hypertension', 'obesity',
    'depression', 'anxiety', 'schizophrenia', 'autism', 'adhd', 'epilepsy',
    'hiv', 'aids', 'hepatitis', 'covid', 'coronavirus', 'influenza', 'flu',
    'breast', 'lung', 'prostate', 'colon', 'colorectal', 'pancreatic', 'ovarian',
    'bladder', 'kidney', 'liver', 'brain', 'skin', 'bone', 'blood',
    'multiple sclerosis', 'ms', 'als', 'fibromyalgia', 'lupus', 'crohn',
    'ulcerative colitis', 'ibd', 'psoriasis', 'eczema', 'allergy', 'allergies',
    'germ cell', 'sarcoma', 'myeloma', 'neuroblastoma', 'glioblastoma',
    'mesothelioma', 'cholangiocarcinoma', 'urothelial', 'renal cell',
    'non-small cell', 'small cell', 'squamous cell', 'basal cell',
    'metastatic', 'stage 1', 'stage 2', 'stage 3', 'stage 4',
    'stage i', 'stage ii', 'stage iii', 'stage iv'
]

US_STATES = [
    'alabama', 'alaska', 'arizona', 'arkansas', 'california', 'colorado',
    'connecticut', 'delaware', 'florida', 'georgia', 'hawaii', 'idaho',
    'illinois', 'indiana', 'iowa', 'kansas', 'kentucky', 'louisiana',
    'maine', 'maryland', 'massachusetts', 'michigan', 'minnesota',
    'mississippi', 'missouri', 'montana', 'nebraska', 'nevada',
    'new hampshire', 'new jersey', 'new mexico', 'new york', 'north carolina',
    'north dakota', 'ohio', 'oklahoma', 'oregon', 'pennsylvania',
    'rhode island', 'south carolina', 'south dakota', 'tennessee', 'texas',
    'utah', 'vermont', 'virginia', 'washington', 'west virginia',
    'wisconsin', 'wyoming', 'district of columbia', 'dc'
]

MAJOR_CITIES = [
    'new york', 'los angeles', 'chicago', 'houston', 'phoenix', 'philadelphia',
    'san antonio', 'san diego', 'dallas', 'san jose', 'austin', 'jacksonville',
    'fort worth', 'columbus', 'charlotte', 'san francisco', 'indianapolis',
    'seattle', 'denver', 'boston', 'nashville', 'baltimore', 'oklahoma city',
    'louisville', 'portland', 'las vegas', 'milwaukee', 'albuquerque',
    'tucson', 'fresno', 'sacramento', 'mesa', 'atlanta', 'miami', 'cleveland',
    'pittsburgh', 'detroit', 'minneapolis', 'st louis', 'tampa'
]


def extract_search_params_basic(query):
    """Extract structured search parameters using keyword matching."""
    query_lower = query.lower()
    params = {
        'condition': None,
        'intervention': None,
        'location': None,
        'status': None
    }

    for keyword, status_value in STATUS_KEYWORDS.items():
        if keyword in query_lower:
            params['status'] = status_value
            break

    for state in US_STATES:
        if state in query_lower:
            params['location'] = state.title()
            break

    if not params['location']:
        for city in MAJOR_CITIES:
            if city in query_lower:
                params['location'] = city.title()
                break

    filler_words = ['find', 'search', 'for', 'show', 'me', 'get', 'list', 'all',
                    'the', 'a', 'an', 'in', 'on', 'at', 'to', 'of', 'with',
                    'using', 'that', 'which', 'are', 'is', 'trials', 'trial',
                    'studies', 'study', 'clinical', 'please', 'can', 'you']

    words = re.findall(r'\b[\w\-]+\b', query_lower)
    intervention_terms = []
    condition_terms = []

    intervention_patterns = [
        r'personalized\s+(?:cancer\s+)?vaccines?',
        r'cancer\s+vaccines?',
        r'car-?t\s+(?:cell\s+)?therapy',
        r'gene\s+therapy',
        r'stem\s+cell\s+(?:therapy|transplant)',
        r'checkpoint\s+inhibitors?',
        r'targeted\s+therapy',
        r'combination\s+therapy',
        r'monoclonal\s+antibod(?:y|ies)',
        r'immunotherapy',
        r'chemotherapy',
        r'radiation\s+(?:therapy)?'
    ]

    for pattern in intervention_patterns:
        match = re.search(pattern, query_lower)
        if match:
            intervention_terms.append(match.group())

    condition_patterns = [
        r'germ\s+cell\s+tumou?rs?',
        r'non-?small\s+cell\s+lung\s+cancer',
        r'small\s+cell\s+lung\s+cancer',
        r'bladder\s+cancer',
        r'breast\s+cancer',
        r'lung\s+cancer',
        r'prostate\s+cancer',
        r'colon\s+cancer',
        r'colorectal\s+cancer',
        r'pancreatic\s+cancer',
        r'ovarian\s+cancer',
        r'kidney\s+cancer',
        r'liver\s+cancer',
        r'brain\s+cancer',
        r'skin\s+cancer',
        r'blood\s+cancer',
        r'type\s+[12]\s+diabetes',
        r'alzheimer\'?s?\s+disease',
        r'parkinson\'?s?\s+disease',
        r'heart\s+disease',
        r'multiple\s+sclerosis',
        r'rheumatoid\s+arthritis',
        r'ulcerative\s+colitis',
        r'renal\s+cell\s+carcinoma',
        r'urothelial\s+carcinoma',
        r'metastatic\s+\w+\s+cancer',
        r'stage\s+(?:i{1,3}v?|[1-4])\w*\s+\w+\s+(?:cancer|carcinoma|tumou?r)',
    ]

    for pattern in condition_patterns:
        match = re.search(pattern, query_lower)
        if match:
            condition_terms.append(match.group())

    if not condition_terms:
        for word in words:
            if word in CONDITION_KEYWORDS and word not in filler_words:
                if not any(word in i for i in intervention_terms):
                    condition_terms.append(word)

    if not intervention_terms:
        for word in words:
            if word in INTERVENTION_KEYWORDS and word not in filler_words:
                intervention_terms.append(word)

    if condition_terms:
        params['condition'] = ' '.join(condition_terms[:3])

    if intervention_terms:
        params['intervention'] = ' '.join(intervention_terms[:2])

    if not params['condition'] and not params['intervention']:
        cleaned = ' '.join([w for w in words if w not in filler_words])
        if cleaned:
            params['condition'] = cleaned

    # Broadness detection: flag queries that are too vague
    broad_terms = ['cancer', 'trials', 'studies', 'disease', 'treatment', 'therapy',
                   'diabetes', 'medicine', 'drug', 'drugs', 'health']
    is_broad = False
    if params['condition'] and not params['intervention'] and not params['location'] and not params['status']:
        if params['condition'].lower().strip() in broad_terms:
            is_broad = True
    params['broad_query'] = is_broad

    return params


# ============================================
# CLINICALTRIALS.GOV API FUNCTIONS
# ============================================

def extract_study_summary(study):
    """Extract key information from a study for quick overview."""
    protocol = study.get('protocolSection', {})
    identification = protocol.get('identificationModule', {})
    status_module = protocol.get('statusModule', {})
    design = protocol.get('designModule', {})
    conditions_module = protocol.get('conditionsModule', {})
    arms_module = protocol.get('armsInterventionsModule', {})
    description_module = protocol.get('descriptionModule', {})
    sponsors_module = protocol.get('sponsorCollaboratorsModule', {})
    contacts_module = protocol.get('contactsLocationsModule', {})

    nct_id = identification.get('nctId')

    interventions = [i.get('name') for i in arms_module.get('interventions', []) if i.get('name')]
    phases = design.get('phases', [])
    conditions = conditions_module.get('conditions', [])
    locations = contacts_module.get('locations', [])

    # Build location summary: "Boston, MA + 12 more sites"
    location_summary = ''
    if locations:
        first_loc = locations[0]
        city = first_loc.get('city', '')
        state = first_loc.get('state', '')
        loc_str = f"{city}, {state}" if city and state else city or state or ''
        remaining = len(locations) - 1
        if remaining > 0:
            location_summary = f"{loc_str} + {remaining} more site{'s' if remaining != 1 else ''}"
        else:
            location_summary = loc_str

    return {
        'nct_id': nct_id,
        'url': f"https://clinicaltrials.gov/study/{nct_id}" if nct_id else None,
        'title': identification.get('officialTitle') or identification.get('briefTitle', 'No title'),
        'status': status_module.get('overallStatus', 'Unknown'),
        'phase': ', '.join(phases) if phases else 'N/A',
        'enrollment': design.get('enrollmentInfo', {}).get('count'),
        'enrollment_type': design.get('enrollmentInfo', {}).get('type', ''),
        'conditions': ', '.join(conditions) if conditions else 'N/A',
        'interventions': ', '.join(interventions) if interventions else 'N/A',
        'summary': description_module.get('briefSummary', ''),
        'last_update': status_module.get('lastUpdatePostDateStruct', {}).get('date'),
        'sponsor': sponsors_module.get('leadSponsor', {}).get('name', ''),
        'start_date': status_module.get('startDateStruct', {}).get('date', ''),
        'completion_date': status_module.get('completionDateStruct', {}).get('date', ''),
        'location_count': len(locations),
        'location_summary': location_summary,
    }


def execute_search(condition=None, intervention=None, term=None, location=None,
                   sponsor=None, status=None, page_size=1000, sort="LastUpdatePostDate:desc",
                   page_token=None):
    """Execute search with structured parameters. Returns up to page_size results per call."""
    params = {'format': 'json', 'pageSize': min(page_size, 1000), 'sort': sort}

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
        response = requests.get(f"{BASE_URL}/studies", params=params, timeout=REQUEST_TIMEOUT)
        response.raise_for_status()
        data = response.json()

        studies = [extract_study_summary(s) for s in data.get('studies', [])]
        return {
            "total_count": data.get('totalCount', 0),
            "studies": studies,
            "has_more": 'nextPageToken' in data,
            "next_page_token": data.get('nextPageToken')
        }
    except requests.exceptions.HTTPError as e:
        if e.response.status_code == 429:
            return {"error": "Rate limit exceeded. Please wait before making more requests."}
        return {"error": f"HTTP error: {e.response.status_code}"}
    except requests.exceptions.Timeout:
        return {"error": "Request timed out. Please try again."}
    except requests.exceptions.RequestException as e:
        return {"error": f"Request failed: {str(e)}"}


def execute_get_study_details(nct_id):
    """Get comprehensive study details by NCT ID."""
    try:
        response = requests.get(f"{BASE_URL}/studies/{nct_id}", timeout=REQUEST_TIMEOUT)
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

        # Extract locations with facility names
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


def execute_search_all_results(condition=None, intervention=None, term=None,
                                location=None, sponsor=None, status=None,
                                sort="LastUpdatePostDate:desc", max_results=50):
    """Execute search with automatic pagination for comprehensive results."""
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
            response = requests.get(f"{BASE_URL}/studies", params=params, timeout=60)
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


def process_tool_call(tool_name, tool_input):
    """Process a tool call and return results."""
    if tool_name == "search_studies":
        return execute_search(
            condition=tool_input.get("condition"),
            intervention=tool_input.get("intervention"),
            term=tool_input.get("term"),
            location=tool_input.get("location"),
            sponsor=tool_input.get("sponsor"),
            status=tool_input.get("status"),
            page_size=tool_input.get("page_size", 10),
            sort=tool_input.get("sort", "LastUpdatePostDate:desc")
        )
    elif tool_name == "get_study_details":
        return execute_get_study_details(tool_input.get("nct_id"))
    elif tool_name == "search_all_results":
        return execute_search_all_results(
            condition=tool_input.get("condition"),
            intervention=tool_input.get("intervention"),
            term=tool_input.get("term"),
            location=tool_input.get("location"),
            sponsor=tool_input.get("sponsor"),
            status=tool_input.get("status"),
            sort=tool_input.get("sort", "LastUpdatePostDate:desc"),
            max_results=tool_input.get("max_results", 50)
        )
    return {"error": f"Unknown tool: {tool_name}"}


# ============================================
# CLAUDE AGENT RUNNER
# ============================================

def get_anthropic_client(api_key):
    """Create an Anthropic client with appropriate timeout settings."""
    import anthropic
    import httpx

    timeout = httpx.Timeout(connect=10.0, read=55.0, write=10.0, pool=10.0)
    return anthropic.Anthropic(api_key=api_key, timeout=timeout, max_retries=2)


def run_claude_agent(query, api_key, system_prompt=None, max_iterations=5,
                     conversation_history=None):
    """Run the Claude agent with tool use.

    Args:
        query: User's query string
        api_key: Anthropic API key
        system_prompt: Optional custom system prompt (defaults to SEARCH_SYSTEM_PROMPT)
        max_iterations: Max tool-use loop iterations
        conversation_history: Optional previous messages for multi-turn

    Returns:
        Dict with success, studies, ai_analysis, tool_executions, conversation_history
    """
    try:
        import anthropic
        import httpx
    except ImportError as e:
        return {"error": f"Required library not available: {e}", "success": False}

    if system_prompt is None:
        system_prompt = SEARCH_SYSTEM_PROMPT

    try:
        client = get_anthropic_client(api_key)

        # Build messages: use conversation history if provided, otherwise start fresh
        if conversation_history:
            messages = list(conversation_history)
            messages.append({"role": "user", "content": query})
        else:
            messages = [{"role": "user", "content": query}]

        all_studies = []
        ai_analysis = ""
        tool_executions = []

        for _ in range(max_iterations):
            response = client.messages.create(
                model="claude-sonnet-4-20250514",
                max_tokens=4096,
                system=system_prompt,
                tools=TOOLS,
                messages=messages
            )

            if response.stop_reason == "tool_use":
                tool_results = []
                for block in response.content:
                    if block.type == "tool_use":
                        tool_name = block.name
                        tool_input = block.input
                        tool_id = block.id

                        result = process_tool_call(tool_name, tool_input)
                        tool_executions.append({"tool": tool_name, "input": tool_input})

                        if "studies" in result:
                            all_studies.extend(result["studies"])
                        elif "nct_id" in result and "error" not in result:
                            all_studies.append(result)

                        tool_results.append({
                            "type": "tool_result",
                            "tool_use_id": tool_id,
                            "content": json.dumps(result)
                        })

                messages.append({"role": "assistant", "content": response.content})
                messages.append({"role": "user", "content": tool_results})
            else:
                for block in response.content:
                    if hasattr(block, 'text'):
                        ai_analysis = block.text
                # Add final assistant message to history
                messages.append({"role": "assistant", "content": response.content})
                break

        search_params = tool_executions[0].get("input", {}) if tool_executions else {}

        return {
            "success": True,
            "studies": all_studies,
            "total": len(all_studies),
            "ai_analysis": ai_analysis,
            "tool_executions": tool_executions,
            "search_params": search_params,
            "conversation_history": _serialize_messages(messages),
            "mode": "claude"
        }
    except Exception as e:
        error_type = type(e).__name__
        error_str = str(e)
        # Friendly messages for common errors
        if 'rate_limit' in error_str.lower() or '429' in error_str:
            return {"error": "Rate limit reached. Please wait a minute and try again.", "success": False}
        if 'timeout' in error_str.lower():
            return {"error": "Request timed out. Please try a simpler query or try again.", "success": False}
        if 'authentication' in error_str.lower() or 'api_key' in error_str.lower() or '401' in error_str:
            return {"error": "API key issue. Please check the Anthropic API key configuration.", "success": False}
        return {"error": f"{error_type}: {error_str}", "success": False}


def _serialize_messages(messages):
    """Serialize Anthropic message objects to JSON-safe dicts for conversation history."""
    serialized = []
    for msg in messages:
        if msg["role"] == "user":
            content = msg["content"]
            if isinstance(content, str):
                serialized.append({"role": "user", "content": content})
            elif isinstance(content, list):
                # Tool results - serialize as-is (already dicts)
                serialized.append({"role": "user", "content": content})
            else:
                serialized.append({"role": "user", "content": str(content)})
        elif msg["role"] == "assistant":
            content = msg["content"]
            if isinstance(content, str):
                serialized.append({"role": "assistant", "content": content})
            elif isinstance(content, list):
                # Content blocks from Claude API - serialize each block
                blocks = []
                for block in content:
                    if hasattr(block, 'type'):
                        if block.type == 'text':
                            blocks.append({"type": "text", "text": block.text})
                        elif block.type == 'tool_use':
                            blocks.append({
                                "type": "tool_use",
                                "id": block.id,
                                "name": block.name,
                                "input": block.input
                            })
                    elif isinstance(block, dict):
                        blocks.append(block)
                serialized.append({"role": "assistant", "content": blocks})
            else:
                serialized.append({"role": "assistant", "content": str(content)})
    return serialized


# ============================================
# JSON RESPONSE HELPERS
# ============================================

def send_json_response(handler, status, data):
    """Send a JSON response from a Vercel handler."""
    handler.send_response(status)
    handler.send_header('Content-Type', 'application/json')
    handler.send_header('Access-Control-Allow-Origin', '*')
    handler.end_headers()
    handler.wfile.write(json.dumps(data).encode())


def handle_cors_preflight(handler):
    """Handle CORS preflight OPTIONS request."""
    handler.send_response(200)
    handler.send_header('Access-Control-Allow-Origin', '*')
    handler.send_header('Access-Control-Allow-Methods', 'POST, OPTIONS')
    handler.send_header('Access-Control-Allow-Headers', 'Content-Type')
    handler.end_headers()


def read_request_body(handler):
    """Read and parse JSON request body."""
    content_length = int(handler.headers.get('Content-Length', 0))
    body = handler.rfile.read(content_length)
    return json.loads(body)


def get_api_key():
    """Get the Anthropic API key from environment."""
    return os.environ.get('ANTHROPIC_API_KEY', '').strip()
