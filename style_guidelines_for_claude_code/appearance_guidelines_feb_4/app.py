"""
ClinicalTrials.gov Search App
=============================
A Streamlit app for querying ClinicalTrials.gov with Betaworks-inspired design.
"""

import streamlit as st
import requests
import pandas as pd
from datetime import datetime
from typing import Optional, Dict, Any, List

# ============================================================================
# PAGE CONFIG - Must be first Streamlit command
# ============================================================================
st.set_page_config(
    page_title="Clinical Trials Search",
    page_icon="🔬",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ============================================================================
# BETAWORKS CSS STYLING
# ============================================================================

def inject_betaworks_css():
    """Inject the complete Betaworks CSS styling."""
    st.markdown("""
    <style>
    /* ====================================================================
       FONT IMPORT
       ==================================================================== */
    @import url('https://fonts.googleapis.com/css2?family=Work+Sans:wght@100;200;300;400;500;600;700&display=swap');
    
    /* ====================================================================
       CSS VARIABLES
       ==================================================================== */
    :root {
        --text-primary: #282828;
        --text-body: #333333;
        --text-inverted: #ffffff;
        --bg-primary: #ffffff;
        --bg-footer: #617b6b;
        --bg-card: #f5f5f5;
        --bg-card-alt: #dddddd;
        --bg-dark: #1a1b1f;
        --accent-primary: rgba(254, 178, 51, 0.65);
        --accent-border: #ffc159;
        --border-light: #8d8d8d;
        --border-dark: #000000;
        --border-input: #a6b1bf;
        --divider: #617b6b;
        --status-recruiting: #4CAF50;
        --status-completed: #2196F3;
        --status-terminated: #f44336;
        --status-other: #9e9e9e;
    }
    
    /* ====================================================================
       BASE STYLES
       ==================================================================== */
    .stApp {
        font-family: 'Work Sans', sans-serif !important;
        background-color: var(--bg-primary);
        color: var(--text-body);
    }
    
    .main .block-container {
        max-width: 1200px;
        padding: 40px 20px;
    }
    
    /* ====================================================================
       TYPOGRAPHY
       ==================================================================== */
    h1, .stMarkdown h1 {
        font-family: 'Work Sans', sans-serif !important;
        font-size: 42px !important;
        font-weight: 300 !important;
        letter-spacing: -1px !important;
        line-height: 1.1 !important;
        color: var(--text-primary) !important;
        margin-bottom: 10px !important;
    }
    
    h2, .stMarkdown h2 {
        font-family: 'Work Sans', sans-serif !important;
        font-size: 32px !important;
        font-weight: 300 !important;
        letter-spacing: -1px !important;
        line-height: 1.1 !important;
        color: var(--text-primary) !important;
        margin-top: 30px !important;
        margin-bottom: 16px !important;
    }
    
    h3, .stMarkdown h3 {
        font-family: 'Work Sans', sans-serif !important;
        font-size: 24px !important;
        font-weight: 300 !important;
        letter-spacing: -1px !important;
        line-height: 1.2 !important;
        color: var(--text-primary) !important;
    }
    
    h4, .stMarkdown h4 {
        font-family: 'Work Sans', sans-serif !important;
        font-size: 18px !important;
        font-weight: 500 !important;
        text-transform: uppercase !important;
        color: #000000 !important;
    }
    
    p, .stMarkdown p, .stText, label {
        font-family: 'Work Sans', sans-serif !important;
        font-size: 16px !important;
        font-weight: 300 !important;
        line-height: 1.5 !important;
        color: var(--text-primary) !important;
    }
    
    /* ====================================================================
       BUTTONS
       ==================================================================== */
    .stButton > button {
        font-family: 'Work Sans', sans-serif !important;
        font-size: 16px !important;
        font-weight: 300 !important;
        background-color: var(--accent-primary) !important;
        border: 1px solid var(--accent-border) !important;
        border-radius: 8px !important;
        color: var(--text-primary) !important;
        padding: 12px 30px !important;
        height: auto !important;
        transition: background-color 0.2s !important;
        width: 100%;
    }
    
    .stButton > button:hover {
        background-color: rgba(254, 178, 51, 0.85) !important;
        border-color: var(--accent-border) !important;
        color: var(--text-primary) !important;
    }
    
    .stButton > button:focus {
        box-shadow: none !important;
        outline: none !important;
    }
    
    .stDownloadButton > button {
        font-family: 'Work Sans', sans-serif !important;
        font-size: 16px !important;
        font-weight: 300 !important;
        background-color: transparent !important;
        border: 1px solid var(--border-light) !important;
        border-radius: 0 !important;
        color: var(--text-primary) !important;
        padding: 10px 30px !important;
    }
    
    .stDownloadButton > button:hover {
        border-color: var(--text-primary) !important;
        background-color: transparent !important;
    }
    
    /* ====================================================================
       FORM ELEMENTS
       ==================================================================== */
    .stTextInput > div > div > input,
    .stTextArea textarea {
        font-family: 'Work Sans', sans-serif !important;
        font-size: 16px !important;
        font-weight: 300 !important;
        border: 1px solid var(--border-input) !important;
        border-radius: 4px !important;
        padding: 12px 16px !important;
        color: var(--text-body) !important;
    }
    
    .stTextInput > div > div > input:focus,
    .stTextArea textarea:focus {
        border-color: var(--text-primary) !important;
        box-shadow: none !important;
    }
    
    .stSelectbox > div > div,
    .stMultiSelect > div > div {
        font-family: 'Work Sans', sans-serif !important;
        border: 1px solid var(--border-input) !important;
        border-radius: 4px !important;
    }
    
    .stSelectbox label,
    .stMultiSelect label,
    .stTextInput label,
    .stNumberInput label {
        font-family: 'Work Sans', sans-serif !important;
        font-size: 14px !important;
        font-weight: 500 !important;
        text-transform: uppercase !important;
        color: var(--text-body) !important;
        letter-spacing: 0.5px !important;
    }
    
    /* ====================================================================
       EXPANDER
       ==================================================================== */
    .streamlit-expanderHeader {
        font-family: 'Work Sans', sans-serif !important;
        font-size: 20px !important;
        font-weight: 300 !important;
        color: #000000 !important;
        background-color: transparent !important;
        border: none !important;
        border-bottom: 1px solid #e0e0e0 !important;
        border-radius: 0 !important;
        padding: 16px 0 !important;
    }
    
    .streamlit-expanderContent {
        font-family: 'Work Sans', sans-serif !important;
        padding: 20px 0 !important;
        border: none !important;
    }
    
    /* ====================================================================
       METRICS
       ==================================================================== */
    [data-testid="stMetricValue"] {
        font-family: 'Work Sans', sans-serif !important;
        font-size: 36px !important;
        font-weight: 300 !important;
        color: var(--text-primary) !important;
    }
    
    [data-testid="stMetricLabel"] {
        font-family: 'Work Sans', sans-serif !important;
        font-size: 12px !important;
        font-weight: 500 !important;
        text-transform: uppercase !important;
        letter-spacing: 0.5px !important;
    }
    
    /* ====================================================================
       DIVIDER
       ==================================================================== */
    hr {
        height: 2px !important;
        background-color: var(--divider) !important;
        border: none !important;
        margin: 40px 0 !important;
    }
    
    /* ====================================================================
       HIDE STREAMLIT BRANDING
       ==================================================================== */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
    
    /* ====================================================================
       CUSTOM COMPONENTS
       ==================================================================== */
    .section-label {
        display: flex;
        align-items: center;
        gap: 20px;
        margin: 30px 0 20px 0;
    }
    
    .section-label span {
        font-family: 'Work Sans', sans-serif;
        font-size: 18px;
        font-weight: 500;
        text-transform: uppercase;
        white-space: nowrap;
        color: #000000;
        letter-spacing: 0.5px;
    }
    
    .section-label::after {
        content: '';
        flex: 1;
        height: 2px;
        background-color: var(--divider);
    }
    
    /* Trial Card */
    .trial-card {
        background-color: var(--bg-card);
        border: 2px solid var(--border-dark);
        padding: 24px;
        margin: 16px 0;
        transition: transform 0.2s, box-shadow 0.2s;
    }
    
    .trial-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 12px rgba(0,0,0,0.1);
    }
    
    .trial-card-title {
        font-family: 'Work Sans', sans-serif;
        font-size: 20px;
        font-weight: 400;
        color: var(--text-primary);
        margin-bottom: 12px;
        line-height: 1.3;
    }
    
    .trial-card-meta {
        font-family: 'Work Sans', sans-serif;
        font-size: 14px;
        font-weight: 300;
        color: var(--text-body);
        margin-bottom: 8px;
    }
    
    .trial-card-id {
        font-family: 'Work Sans', sans-serif;
        font-size: 12px;
        font-weight: 500;
        color: var(--border-light);
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }
    
    /* Status badges */
    .status-badge {
        display: inline-block;
        padding: 4px 12px;
        border-radius: 4px;
        font-family: 'Work Sans', sans-serif;
        font-size: 12px;
        font-weight: 500;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }
    
    .status-recruiting {
        background-color: rgba(76, 175, 80, 0.15);
        color: #2e7d32;
        border: 1px solid #4CAF50;
    }
    
    .status-completed {
        background-color: rgba(33, 150, 243, 0.15);
        color: #1565c0;
        border: 1px solid #2196F3;
    }
    
    .status-terminated {
        background-color: rgba(244, 67, 54, 0.15);
        color: #c62828;
        border: 1px solid #f44336;
    }
    
    .status-other {
        background-color: rgba(158, 158, 158, 0.15);
        color: #616161;
        border: 1px solid #9e9e9e;
    }
    
    /* Info box */
    .info-box {
        background-color: rgba(97, 123, 107, 0.1);
        border-left: 4px solid var(--divider);
        padding: 16px 20px;
        margin: 20px 0;
        font-family: 'Work Sans', sans-serif;
    }
    
    /* CTA Banner */
    .cta-banner {
        background-color: var(--accent-primary);
        border: 1px solid var(--accent-border);
        border-radius: 8px;
        padding: 12px 24px;
        text-align: center;
        margin-bottom: 30px;
    }
    
    .cta-banner p {
        margin: 0 !important;
        font-size: 14px !important;
    }
    
    /* Footer */
    .custom-footer {
        background-color: var(--bg-footer);
        color: var(--text-inverted);
        padding: 40px;
        margin-top: 60px;
        margin-left: calc(-50vw + 50%);
        margin-right: calc(-50vw + 50%);
        width: 100vw;
    }
    
    .custom-footer p {
        color: var(--text-inverted) !important;
    }
    
    /* Spinner */
    .stSpinner > div {
        border-color: var(--accent-border) !important;
    }
    
    /* DataFrame styling */
    .stDataFrame {
        border: 1px solid var(--border-input) !important;
    }
    
    /* Tab styling */
    .stTabs [data-baseweb="tab-list"] {
        gap: 0;
        border-bottom: 2px solid #e0e0e0;
    }
    
    .stTabs [data-baseweb="tab"] {
        font-family: 'Work Sans', sans-serif !important;
        font-weight: 400 !important;
        font-size: 16px !important;
        color: var(--text-body) !important;
        background-color: transparent !important;
        border: none !important;
        border-bottom: 2px solid transparent !important;
        padding: 12px 24px !important;
        margin-bottom: -2px;
    }
    
    .stTabs [aria-selected="true"] {
        color: var(--text-primary) !important;
        border-bottom: 2px solid #000000 !important;
        background-color: transparent !important;
    }
    
    </style>
    """, unsafe_allow_html=True)


# ============================================================================
# COMPONENT HELPERS
# ============================================================================

def section_label(text: str):
    """Render a section label with a horizontal line."""
    st.markdown(f"""
    <div class="section-label">
        <span>{text}</span>
    </div>
    """, unsafe_allow_html=True)


def get_status_class(status: str) -> str:
    """Get CSS class for trial status."""
    status_lower = status.lower() if status else ""
    if "recruiting" in status_lower and "not" not in status_lower:
        return "status-recruiting"
    elif "completed" in status_lower:
        return "status-completed"
    elif "terminated" in status_lower or "withdrawn" in status_lower:
        return "status-terminated"
    else:
        return "status-other"


def trial_card(trial: Dict[str, Any]):
    """Render a trial card."""
    nct_id = trial.get("nctId", "N/A")
    title = trial.get("briefTitle", "No title available")
    status = trial.get("overallStatus", "Unknown")
    phase = trial.get("phase", "N/A")
    conditions = trial.get("conditions", [])
    sponsor = trial.get("sponsor", "N/A")
    start_date = trial.get("startDate", "N/A")
    
    conditions_str = ", ".join(conditions[:3]) if conditions else "N/A"
    if len(conditions) > 3:
        conditions_str += f" (+{len(conditions) - 3} more)"
    
    status_class = get_status_class(status)
    
    st.markdown(f"""
    <div class="trial-card">
        <div class="trial-card-id">{nct_id}</div>
        <div class="trial-card-title">{title}</div>
        <div style="margin: 12px 0;">
            <span class="status-badge {status_class}">{status}</span>
            {f'<span style="margin-left: 8px; font-size: 14px; color: #666;">Phase: {phase}</span>' if phase and phase != "N/A" else ''}
        </div>
        <div class="trial-card-meta"><strong>Conditions:</strong> {conditions_str}</div>
        <div class="trial-card-meta"><strong>Sponsor:</strong> {sponsor}</div>
        <div class="trial-card-meta"><strong>Start Date:</strong> {start_date}</div>
    </div>
    """, unsafe_allow_html=True)
    
    return nct_id


def info_box(content: str):
    """Render an info box."""
    st.markdown(f"""
    <div class="info-box">
        {content}
    </div>
    """, unsafe_allow_html=True)


def footer():
    """Render the footer."""
    st.markdown("""
    <div class="custom-footer">
        <div style="max-width: 1200px; margin: 0 auto; display: flex; justify-content: space-between; flex-wrap: wrap; gap: 40px;">
            <div>
                <p style="font-size: 20px; font-weight: 400; margin-bottom: 12px;">Clinical Trials Search</p>
                <p style="opacity: 0.8; font-size: 14px;">Data sourced from ClinicalTrials.gov</p>
            </div>
            <div>
                <p style="opacity: 0.8; font-size: 14px;">
                    This tool queries the ClinicalTrials.gov API.<br>
                    For official information, visit <a href="https://clinicaltrials.gov" target="_blank" style="color: white !important; text-decoration: underline;">clinicaltrials.gov</a>
                </p>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)


# ============================================================================
# API FUNCTIONS
# ============================================================================

CLINICALTRIALS_API_BASE = "https://clinicaltrials.gov/api/v2"

def search_trials(
    query: str,
    status: Optional[List[str]] = None,
    phase: Optional[List[str]] = None,
    condition: Optional[str] = None,
    intervention: Optional[str] = None,
    location: Optional[str] = None,
    page_size: int = 20,
    page_token: Optional[str] = None
) -> Dict[str, Any]:
    """
    Search ClinicalTrials.gov for studies.
    
    Args:
        query: Search query string
        status: List of status filters (e.g., ["RECRUITING", "COMPLETED"])
        phase: List of phase filters (e.g., ["PHASE1", "PHASE2"])
        condition: Condition/disease filter
        intervention: Intervention/treatment filter
        location: Location filter
        page_size: Number of results per page
        page_token: Token for pagination
    
    Returns:
        API response with studies and metadata
    """
    url = f"{CLINICALTRIALS_API_BASE}/studies"
    
    params = {
        "format": "json",
        "pageSize": page_size,
        "fields": "NCTId,BriefTitle,OverallStatus,Phase,Condition,InterventionName,LeadSponsorName,StartDate,CompletionDate,EnrollmentCount,LocationCity,LocationState,LocationCountry,BriefSummary"
    }
    
    # Build query
    query_parts = []
    if query:
        query_parts.append(query)
    if condition:
        query_parts.append(f"AREA[Condition]{condition}")
    if intervention:
        query_parts.append(f"AREA[InterventionName]{intervention}")
    if location:
        query_parts.append(f"AREA[LocationCountry]{location}")
    
    if query_parts:
        params["query.term"] = " AND ".join(query_parts)
    
    # Add filters
    if status:
        params["filter.overallStatus"] = ",".join(status)
    
    if phase:
        params["filter.phase"] = ",".join(phase)
    
    if page_token:
        params["pageToken"] = page_token
    
    try:
        response = requests.get(url, params=params, timeout=30)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        return {"error": str(e)}


def get_study_details(nct_id: str) -> Dict[str, Any]:
    """
    Get detailed information about a specific study.
    
    Args:
        nct_id: The NCT ID of the study
    
    Returns:
        Detailed study information
    """
    url = f"{CLINICALTRIALS_API_BASE}/studies/{nct_id}"
    
    try:
        response = requests.get(url, params={"format": "json"}, timeout=30)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        return {"error": str(e)}


def parse_study(study_data: Dict[str, Any]) -> Dict[str, Any]:
    """Parse study data from API response into a cleaner format."""
    protocol = study_data.get("protocolSection", {})
    identification = protocol.get("identificationModule", {})
    status_module = protocol.get("statusModule", {})
    description = protocol.get("descriptionModule", {})
    design = protocol.get("designModule", {})
    conditions_module = protocol.get("conditionsModule", {})
    interventions = protocol.get("armsInterventionsModule", {})
    sponsor = protocol.get("sponsorCollaboratorsModule", {})
    locations = protocol.get("contactsLocationsModule", {})
    
    # Get locations list
    location_list = locations.get("locations", [])
    location_strs = []
    for loc in location_list[:5]:
        city = loc.get("city", "")
        state = loc.get("state", "")
        country = loc.get("country", "")
        parts = [p for p in [city, state, country] if p]
        if parts:
            location_strs.append(", ".join(parts))
    
    return {
        "nctId": identification.get("nctId", "N/A"),
        "briefTitle": identification.get("briefTitle", "N/A"),
        "officialTitle": identification.get("officialTitle", "N/A"),
        "overallStatus": status_module.get("overallStatus", "N/A"),
        "phase": ", ".join(design.get("phases", ["N/A"])),
        "conditions": conditions_module.get("conditions", []),
        "interventions": [i.get("name", "") for i in interventions.get("interventions", [])],
        "sponsor": sponsor.get("leadSponsor", {}).get("name", "N/A"),
        "briefSummary": description.get("briefSummary", "N/A"),
        "startDate": status_module.get("startDateStruct", {}).get("date", "N/A"),
        "completionDate": status_module.get("completionDateStruct", {}).get("date", "N/A"),
        "enrollment": design.get("enrollmentInfo", {}).get("count", "N/A"),
        "locations": location_strs,
        "url": f"https://clinicaltrials.gov/study/{identification.get('nctId', '')}"
    }


# ============================================================================
# MAIN APP
# ============================================================================

def main():
    # Inject CSS
    inject_betaworks_css()
    
    # Header
    st.markdown("""
    <div class="cta-banner">
        <p>🔬 Search over 500,000 clinical trials from ClinicalTrials.gov</p>
    </div>
    """, unsafe_allow_html=True)
    
    st.title("Clinical Trials Search")
    st.markdown("Find clinical studies for conditions, treatments, and interventions worldwide.")
    
    st.divider()
    
    # ----- SEARCH SECTION -----
    section_label("Search")
    
    # Main search input
    query = st.text_input(
        "Search Query",
        placeholder="Enter disease, condition, treatment, or keyword...",
        help="Search across trial titles, conditions, and interventions"
    )
    
    # Advanced filters in columns
    with st.expander("Advanced Filters", expanded=False):
        col1, col2 = st.columns(2)
        
        with col1:
            condition_filter = st.text_input(
                "Condition/Disease",
                placeholder="e.g., Diabetes, Cancer, Alzheimer's"
            )
            
            status_options = [
                "RECRUITING",
                "NOT_YET_RECRUITING",
                "ACTIVE_NOT_RECRUITING",
                "COMPLETED",
                "ENROLLING_BY_INVITATION",
                "SUSPENDED",
                "TERMINATED",
                "WITHDRAWN"
            ]
            status_filter = st.multiselect(
                "Trial Status",
                options=status_options,
                default=None,
                help="Filter by recruitment status"
            )
        
        with col2:
            intervention_filter = st.text_input(
                "Intervention/Treatment",
                placeholder="e.g., Metformin, Surgery, Behavioral"
            )
            
            phase_options = [
                ("Early Phase 1", "EARLY_PHASE1"),
                ("Phase 1", "PHASE1"),
                ("Phase 2", "PHASE2"),
                ("Phase 3", "PHASE3"),
                ("Phase 4", "PHASE4"),
                ("Not Applicable", "NA")
            ]
            phase_filter = st.multiselect(
                "Trial Phase",
                options=[p[1] for p in phase_options],
                format_func=lambda x: dict([(p[1], p[0]) for p in phase_options]).get(x, x),
                default=None,
                help="Filter by trial phase"
            )
        
        location_filter = st.text_input(
            "Country",
            placeholder="e.g., United States, Germany, Japan"
        )
        
        results_per_page = st.select_slider(
            "Results per page",
            options=[10, 20, 50, 100],
            value=20
        )
    
    # Search button
    col1, col2, col3 = st.columns([1, 1, 1])
    with col2:
        search_clicked = st.button("Search Trials", use_container_width=True)
    
    # ----- RESULTS SECTION -----
    if search_clicked or st.session_state.get("last_search"):
        if search_clicked:
            # Store search params
            st.session_state["last_search"] = {
                "query": query,
                "condition": condition_filter if 'condition_filter' in dir() else None,
                "intervention": intervention_filter if 'intervention_filter' in dir() else None,
                "status": status_filter if 'status_filter' in dir() else None,
                "phase": phase_filter if 'phase_filter' in dir() else None,
                "location": location_filter if 'location_filter' in dir() else None,
                "page_size": results_per_page if 'results_per_page' in dir() else 20
            }
        
        search_params = st.session_state.get("last_search", {})
        
        if not search_params.get("query") and not search_params.get("condition") and not search_params.get("intervention"):
            info_box("Please enter a search query, condition, or intervention to search.")
        else:
            st.divider()
            section_label("Results")
            
            with st.spinner("Searching ClinicalTrials.gov..."):
                results = search_trials(
                    query=search_params.get("query", ""),
                    condition=search_params.get("condition"),
                    intervention=search_params.get("intervention"),
                    status=search_params.get("status"),
                    phase=search_params.get("phase"),
                    location=search_params.get("location"),
                    page_size=search_params.get("page_size", 20)
                )
            
            if "error" in results:
                st.error(f"Error searching trials: {results['error']}")
            else:
                studies = results.get("studies", [])
                total_count = results.get("totalCount", 0)
                
                # Display metrics
                col1, col2, col3 = st.columns(3)
                col1.metric("Total Matching", f"{total_count:,}")
                col2.metric("Showing", len(studies))
                col3.metric("Page", "1")
                
                if not studies:
                    info_box("No trials found matching your criteria. Try broadening your search.")
                else:
                    # Tabs for different views
                    tab1, tab2 = st.tabs(["Card View", "Table View"])
                    
                    with tab1:
                        # Parse and display trials as cards
                        for study in studies:
                            parsed = parse_study(study)
                            with st.container():
                                nct_id = trial_card(parsed)
                                
                                # View details button
                                col1, col2, col3 = st.columns([1, 1, 2])
                                with col1:
                                    if st.button(f"View Details", key=f"details_{nct_id}"):
                                        st.session_state["selected_trial"] = nct_id
                                with col2:
                                    st.markdown(
                                        f'<a href="{parsed["url"]}" target="_blank" style="font-size: 14px;">View on ClinicalTrials.gov →</a>',
                                        unsafe_allow_html=True
                                    )
                    
                    with tab2:
                        # Parse all studies for table
                        table_data = []
                        for study in studies:
                            parsed = parse_study(study)
                            table_data.append({
                                "NCT ID": parsed["nctId"],
                                "Title": parsed["briefTitle"][:80] + "..." if len(parsed["briefTitle"]) > 80 else parsed["briefTitle"],
                                "Status": parsed["overallStatus"],
                                "Phase": parsed["phase"],
                                "Sponsor": parsed["sponsor"],
                                "Start Date": parsed["startDate"]
                            })
                        
                        df = pd.DataFrame(table_data)
                        st.dataframe(df, use_container_width=True, hide_index=True)
                        
                        # Download option
                        csv = df.to_csv(index=False)
                        st.download_button(
                            "Download Results (CSV)",
                            csv,
                            "clinical_trials_results.csv",
                            "text/csv"
                        )
    
    # ----- TRIAL DETAILS MODAL -----
    if st.session_state.get("selected_trial"):
        st.divider()
        section_label("Trial Details")
        
        nct_id = st.session_state["selected_trial"]
        
        with st.spinner(f"Loading details for {nct_id}..."):
            details = get_study_details(nct_id)
        
        if "error" in details:
            st.error(f"Error loading trial details: {details['error']}")
        else:
            parsed = parse_study(details)
            
            # Header
            st.markdown(f"### {parsed['briefTitle']}")
            
            status_class = get_status_class(parsed['overallStatus'])
            st.markdown(f"""
            <span class="status-badge {status_class}">{parsed['overallStatus']}</span>
            <span style="margin-left: 12px; color: #666;">NCT ID: {parsed['nctId']}</span>
            """, unsafe_allow_html=True)
            
            st.markdown("")
            
            # Details grid
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown("**Phase**")
                st.markdown(parsed['phase'] or "Not specified")
                
                st.markdown("**Conditions**")
                st.markdown(", ".join(parsed['conditions']) if parsed['conditions'] else "Not specified")
                
                st.markdown("**Interventions**")
                st.markdown(", ".join(parsed['interventions']) if parsed['interventions'] else "Not specified")
                
                st.markdown("**Sponsor**")
                st.markdown(parsed['sponsor'])
            
            with col2:
                st.markdown("**Start Date**")
                st.markdown(parsed['startDate'])
                
                st.markdown("**Completion Date**")
                st.markdown(parsed['completionDate'])
                
                st.markdown("**Enrollment**")
                st.markdown(str(parsed['enrollment']))
                
                st.markdown("**Locations**")
                if parsed['locations']:
                    for loc in parsed['locations']:
                        st.markdown(f"• {loc}")
                else:
                    st.markdown("Not specified")
            
            # Summary
            st.markdown("**Summary**")
            st.markdown(parsed['briefSummary'])
            
            # Link to full details
            st.markdown(f"""
            <div style="margin-top: 20px;">
                <a href="{parsed['url']}" target="_blank" style="font-size: 16px;">
                    View full details on ClinicalTrials.gov →
                </a>
            </div>
            """, unsafe_allow_html=True)
            
            # Clear selection button
            if st.button("← Back to Results"):
                st.session_state["selected_trial"] = None
                st.rerun()
    
    # Footer
    footer()


if __name__ == "__main__":
    main()
