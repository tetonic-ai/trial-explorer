"""
Vercel Serverless Function for Clinical Trials Search

Supports two modes:
1. Claude Agentic Mode - Uses Claude's tool use to parse queries intelligently
2. Basic Keyword Mode - Uses regex/keyword extraction for faster, simpler parsing
"""

from http.server import BaseHTTPRequestHandler
import json
import os
import re
import requests

# API Configuration
BASE_URL = "https://clinicaltrials.gov/api/v2"
REQUEST_TIMEOUT = 30

# ============================================
# BASIC KEYWORD EXTRACTION MODE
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
    'ulcerative colitis', 'ibd', 'psoriasis', 'eczema', 'allergy', 'allergies'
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
        r'ulcerative\s+colitis'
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

    return params


# ============================================
# CLAUDE AGENTIC MODE (matches Streamlit skill)
# ============================================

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
                    "enum": ["RECRUITING", "NOT_YET_RECRUITING", "ENROLLING_BY_INVITATION",
                             "ACTIVE_NOT_RECRUITING", "SUSPENDED", "TERMINATED", "COMPLETED", "WITHDRAWN"],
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
                "status": {
                    "type": "string",
                    "enum": ["RECRUITING", "NOT_YET_RECRUITING", "ACTIVE_NOT_RECRUITING", "COMPLETED"],
                    "description": "Study status filter"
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

# System prompt matching the Streamlit skill
SYSTEM_PROMPT = """You have access to the ClinicalTrials.gov database through three tools:

1. **search_studies**: Search for clinical trials by condition, intervention, location, sponsor, and status
   - Use this for initial searches and when you need a small number of results
   - Returns trial summaries with NCT ID, title, status, phase, conditions, and interventions

2. **get_study_details**: Get detailed information about a specific trial by NCT ID
   - Use this when you need comprehensive information about a particular trial
   - Returns eligibility criteria, all locations, detailed descriptions, sponsors

3. **search_all_results**: Search with automatic pagination for more comprehensive results
   - Use this when you need more than 10 results
   - Limited to 200 results to respect API rate limits

**Important Guidelines:**
- Always include clickable links to trials: https://clinicaltrials.gov/study/{NCT_ID}
- Validate that results match the user's criteria before presenting
- For status filters: RECRUITING means currently accepting participants
- Be aware of the ~50 requests/minute rate limit
- When combining criteria (e.g., condition + intervention), ensure results match ALL criteria

**Presenting Results:**
- Lead with the most relevant trials
- Include: NCT ID (as link), title, status, phase, conditions, interventions, and brief summary
- Highlight key eligibility criteria when relevant
- Note if there are more results available"""


def run_claude_agent(query, api_key, max_iterations=3):
    """Run the Claude agent with tool use."""
    try:
        import anthropic
        import httpx
    except ImportError as e:
        return {"error": f"Required library not available: {e}", "success": False}

    try:
        # Configure client with appropriate timeout settings
        timeout = httpx.Timeout(
            connect=10.0,
            read=55.0,
            write=10.0,
            pool=10.0
        )

        client = anthropic.Anthropic(
            api_key=api_key,
            timeout=timeout,
            max_retries=2
        )

        messages = [{"role": "user", "content": query}]
        all_studies = []
        ai_analysis = ""
        tool_executions = []

        for _ in range(max_iterations):
            response = client.messages.create(
                model="claude-sonnet-4-20250514",
                max_tokens=2048,  # Reduced for faster response
                system=SYSTEM_PROMPT,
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
                break

        search_params = tool_executions[0].get("input", {}) if tool_executions else {}

        return {
            "success": True,
            "studies": all_studies,
            "total": len(all_studies),
            "ai_analysis": ai_analysis,
            "tool_executions": tool_executions,
            "search_params": search_params,
            "mode": "claude"
        }
    except anthropic.APIConnectionError as e:
        return {"error": f"API Connection Error: {str(e)}", "success": False}
    except anthropic.RateLimitError as e:
        return {"error": f"Rate limit exceeded. Please try again later.", "success": False}
    except anthropic.APIStatusError as e:
        return {"error": f"API Error (status {e.status_code}): {str(e)}", "success": False}
    except httpx.TimeoutException as e:
        return {"error": f"Request timed out. Please try again.", "success": False}
    except Exception as e:
        return {"error": f"Error: {type(e).__name__}: {str(e)}", "success": False}


def process_tool_call(tool_name, tool_input):
    """Process a tool call."""
    if tool_name == "search_studies":
        return execute_search(
            condition=tool_input.get("condition"),
            intervention=tool_input.get("intervention"),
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
            status=tool_input.get("status"),
            max_results=tool_input.get("max_results", 50)
        )
    return {"error": f"Unknown tool: {tool_name}"}


# ============================================
# SHARED FUNCTIONS
# ============================================

def extract_study_summary(study):
    """Extract key information from a study."""
    protocol = study.get('protocolSection', {})
    identification = protocol.get('identificationModule', {})
    status_module = protocol.get('statusModule', {})
    design = protocol.get('designModule', {})
    conditions_module = protocol.get('conditionsModule', {})
    arms_module = protocol.get('armsInterventionsModule', {})
    description_module = protocol.get('descriptionModule', {})

    nct_id = identification.get('nctId')

    interventions = [i.get('name') for i in arms_module.get('interventions', []) if i.get('name')]
    phases = design.get('phases', [])
    conditions = conditions_module.get('conditions', [])

    return {
        'nct_id': nct_id,
        'url': f"https://clinicaltrials.gov/study/{nct_id}" if nct_id else None,
        'title': identification.get('officialTitle') or identification.get('briefTitle', 'No title'),
        'status': status_module.get('overallStatus', 'Unknown'),
        'phase': ', '.join(phases) if phases else 'N/A',
        'conditions': ', '.join(conditions) if conditions else 'N/A',
        'interventions': ', '.join(interventions) if interventions else 'N/A',
        'summary': description_module.get('briefSummary', '')
    }


def execute_search(condition=None, intervention=None, location=None,
                   sponsor=None, status=None, page_size=10, sort="LastUpdatePostDate:desc"):
    """Execute search with structured parameters."""
    params = {'format': 'json', 'pageSize': min(page_size, 1000), 'sort': sort}

    if condition:
        params['query.cond'] = condition
    if intervention:
        params['query.intr'] = intervention
    if location:
        params['query.locn'] = location
    if sponsor:
        params['query.spons'] = sponsor
    if status:
        params['filter.overallStatus'] = status

    try:
        response = requests.get(f"{BASE_URL}/studies", params=params, timeout=REQUEST_TIMEOUT)
        response.raise_for_status()
        data = response.json()

        studies = [extract_study_summary(s) for s in data.get('studies', [])]
        return {"total_count": data.get('totalCount', 0), "studies": studies, "has_more": 'nextPageToken' in data}
    except Exception as e:
        return {"error": str(e), "studies": []}


def execute_get_study_details(nct_id):
    """Get study details by NCT ID."""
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

        return {
            "nct_id": nct_id,
            "url": f"https://clinicaltrials.gov/study/{nct_id}",
            "title": identification.get('officialTitle') or identification.get('briefTitle'),
            "status": status_module.get('overallStatus'),
            "phase": design.get('phases', []),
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
            "interventions": arms_module.get('interventions', []),
            "locations": locations,
            "total_locations": len(contacts_module.get('locations', [])),
            "sponsors": sponsors_module,
            "last_update": status_module.get('lastUpdatePostDateStruct', {})
        }
    except Exception as e:
        return {"error": str(e)}


def execute_search_all_results(condition=None, intervention=None, status=None, max_results=50):
    """Execute search with automatic pagination for comprehensive results."""
    all_studies = []
    page_token = None
    max_results = min(max_results, 200)  # Cap at 200 to prevent excessive API calls

    while len(all_studies) < max_results:
        params = {
            'pageSize': min(100, max_results - len(all_studies)),
            'format': 'json'
        }
        if condition:
            params['query.cond'] = condition
        if intervention:
            params['query.intr'] = intervention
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
                    "total_retrieved": len(all_studies)
                }
            return {"error": f"HTTP error: {e.response.status_code}", "partial_results": all_studies}
        except Exception as e:
            return {"error": str(e), "partial_results": all_studies}

    return {
        "total_retrieved": len(all_studies),
        "studies": all_studies[:max_results]
    }


# ============================================
# HTTP HANDLER
# ============================================

class handler(BaseHTTPRequestHandler):
    def do_POST(self):
        content_length = int(self.headers.get('Content-Length', 0))
        body = self.rfile.read(content_length)

        try:
            data = json.loads(body)
            query = data.get("query", "")
            max_results = data.get("max_results", 20)
            mode = data.get("mode", "basic")

            if not query:
                self._send_json(400, {"error": "Query is required"})
                return

            if mode == "claude":
                api_key = os.environ.get('ANTHROPIC_API_KEY', '').strip()
                if not api_key:
                    self._send_json(200, {"error": "Claude mode requires ANTHROPIC_API_KEY", "success": False})
                    return

                result = run_claude_agent(query, api_key)
                result["original_query"] = query
                self._send_json(200, result)
            else:
                search_params = extract_search_params_basic(query)
                result = execute_search(
                    condition=search_params['condition'],
                    intervention=search_params['intervention'],
                    location=search_params['location'],
                    status=search_params['status'],
                    page_size=max_results
                )

                self._send_json(200, {
                    "success": True,
                    "studies": result.get("studies", []),
                    "total": len(result.get("studies", [])),
                    "total_count": result.get("total_count", 0),
                    "search_params": search_params,
                    "original_query": query,
                    "mode": "basic"
                })

        except Exception as e:
            self._send_json(500, {"error": str(e), "success": False})

    def _send_json(self, status, data):
        self.send_response(status)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()
        self.wfile.write(json.dumps(data).encode())

    def do_OPTIONS(self):
        self.send_response(200)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.end_headers()
