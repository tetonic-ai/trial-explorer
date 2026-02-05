import streamlit as st
import anthropic
import os
import sys
from dotenv import load_dotenv
import json
import pathlib

# Add streamlit_app to path for imports
sys.path.insert(0, str(pathlib.Path(__file__).parent))

from agent.executor import AgentExecutor
from agent.registry import SkillRegistry

# Load environment variables
env_path = pathlib.Path(__file__).parent.parent / '.env'
load_dotenv(env_path)

# Page configuration - Professional, no emojis (AI slop pattern)
st.set_page_config(
    page_title="Clinical Trials Explorer",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS - Professional Medical App Design (2026)
# Based on research: Inter typography, medical color schemes, minimalist SaaS design
st.markdown("""
    <style>
    /* ============================================
       Design System Foundation
       Based on 2026 best practices for medical/SaaS apps
       ============================================ */

    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

    :root {
        /* Typography - Inter font system (2026 UI standard)
           Source: https://mockuuups.studio/blog/post/best-fonts-for-apps/ */
        --font-base: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Roboto', sans-serif;
        --font-mono: 'SF Mono', Monaco, 'Cascadia Code', Consolas, monospace;

        /* 8px spacing scale (Atomic Design methodology) */
        --space-1: 0.5rem;   /* 8px */
        --space-2: 1rem;     /* 16px */
        --space-3: 1.5rem;   /* 24px */
        --space-4: 2rem;     /* 32px */
        --space-5: 2.5rem;   /* 40px */
        --space-6: 3rem;     /* 48px */
        --space-8: 4rem;     /* 64px */

        /* Type scale (1.25 ratio) - professional hierarchy */
        --text-xs: 0.75rem;     /* 12px */
        --text-sm: 0.875rem;    /* 14px */
        --text-base: 1rem;      /* 16px */
        --text-lg: 1.125rem;    /* 18px */
        --text-xl: 1.25rem;     /* 20px */
        --text-2xl: 1.5rem;     /* 24px */
        --text-3xl: 1.875rem;   /* 30px */

        /* Medical Professional Color Palette
           Inspired by: https://piktochart.com/tips/medical-color-palette
           Deep teal (trust, medical) + warm terracotta (human touch) */
        --primary: #0d7377;        /* Deep teal - medical professionalism */
        --primary-dark: #0a5b5e;
        --primary-light: #14919a;
        --accent: #c1666b;         /* Warm terracotta/clay - human warmth */
        --accent-dark: #a85459;
        --accent-light: #d48589;

        /* Neutral palette - Cloud Dancer inspired (Pantone 2026)
           Source: https://www.loungelizard.com/blog/web-design-color-trends/ */
        --white: #ffffff;
        --gray-50: #f9fafb;
        --gray-100: #f3f4f6;
        --gray-200: #e5e7eb;
        --gray-300: #d1d5db;
        --gray-400: #9ca3af;
        --gray-500: #6b7280;
        --gray-600: #4b5563;
        --gray-700: #374151;
        --gray-800: #1f2937;
        --gray-900: #111827;

        /* Semantic colors - medical context */
        --success: #10b981;      /* Green - positive health outcomes */
        --info: #3b82f6;         /* Blue - informational */
        --warning: #f59e0b;      /* Amber - caution */
        --danger: #ef4444;       /* Red - critical alerts */

        /* Shadows - subtle, professional (SaaS trend 2026) */
        --shadow-xs: 0 1px 2px 0 rgba(0, 0, 0, 0.05);
        --shadow-sm: 0 1px 3px 0 rgba(0, 0, 0, 0.1);
        --shadow-md: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
        --shadow-lg: 0 10px 15px -3px rgba(0, 0, 0, 0.1);

        /* Border radius - modern but not excessive */
        --radius-sm: 0.375rem;   /* 6px */
        --radius-md: 0.5rem;     /* 8px */
        --radius-lg: 0.75rem;    /* 12px */
    }

    /* ============================================
       Global Typography
       ============================================ */

    * {
        font-family: var(--font-base);
    }

    .main {
        padding: 0 var(--space-2);
        background-color: var(--gray-50);
    }

    /* Remove Streamlit branding */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}

    /* ============================================
       Header & Title
       ============================================ */

    .stTitle {
        color: var(--gray-900);
        font-size: var(--text-3xl) !important;
        font-weight: 700;
        line-height: 1.2;
        letter-spacing: -0.02em;
        margin-bottom: var(--space-2);
    }

    /* Header badge - professional, no emojis */
    .app-badge {
        background: var(--primary);
        color: var(--white);
        padding: var(--space-1) var(--space-3);
        border-radius: var(--radius-sm);
        display: inline-block;
        font-size: var(--text-xs);
        font-weight: 600;
        margin-bottom: var(--space-3);
        letter-spacing: 0.05em;
        text-transform: uppercase;
    }

    .subtitle {
        color: var(--gray-600);
        font-size: var(--text-lg);
        font-weight: 400;
        margin-bottom: var(--space-4);
        line-height: 1.5;
    }

    .section-header {
        color: var(--gray-900);
        font-size: var(--text-2xl);
        font-weight: 700;
        margin-top: var(--space-6);
        margin-bottom: var(--space-4);
        letter-spacing: -0.01em;
    }

    /* ============================================
       Card Components (2026 SaaS trend)
       Source: https://muz.li/blog/best-dashboard-design-examples-inspirations-for-2026/
       ============================================ */

    .info-card {
        background: var(--white);
        padding: var(--space-4);
        border-radius: var(--radius-lg);
        border: 1px solid var(--gray-200);
        box-shadow: var(--shadow-sm);
        margin-bottom: var(--space-3);
    }

    .info-card h3 {
        color: var(--gray-900);
        font-size: var(--text-xl);
        font-weight: 600;
        margin-bottom: var(--space-2);
    }

    .info-card p {
        color: var(--gray-600);
        font-size: var(--text-base);
        line-height: 1.6;
        margin-bottom: var(--space-2);
    }

    /* ============================================
       Form Elements
       ============================================ */

    .stTextArea label {
        color: var(--gray-700);
        font-weight: 600;
        font-size: var(--text-sm);
    }

    .stTextArea textarea {
        border: 1px solid var(--gray-300);
        border-radius: var(--radius-md);
        font-family: var(--font-base);
        font-size: var(--text-base);
    }

    .stTextArea textarea:focus {
        border-color: var(--primary);
        box-shadow: 0 0 0 3px rgba(13, 115, 119, 0.1);
    }

    /* ============================================
       Buttons - Minimal, Professional
       ============================================ */

    .stButton button {
        font-family: var(--font-base);
        font-weight: 600;
        font-size: var(--text-sm);
        border-radius: var(--radius-md);
        padding: var(--space-2) var(--space-4);
        transition: all 200ms ease;
    }

    .stButton button[kind="primary"] {
        background: var(--primary);
        border: none;
    }

    .stButton button[kind="primary"]:hover {
        background: var(--primary-dark);
        box-shadow: var(--shadow-md);
    }

    /* ============================================
       Status Badges - Medical Context
       ============================================ */

    .status-badge {
        display: inline-block;
        padding: 0.375rem 0.75rem;
        border-radius: var(--radius-sm);
        font-size: var(--text-xs);
        font-weight: 600;
        letter-spacing: 0.025em;
        margin-right: var(--space-2);
        margin-bottom: var(--space-1);
    }

    .badge-recruiting {
        background: #d1fae5;
        color: #065f46;
    }

    .badge-active {
        background: #dbeafe;
        color: #1e40af;
    }

    .badge-completed {
        background: var(--gray-200);
        color: var(--gray-700);
    }

    .badge-phase {
        background: #fef3c7;
        color: #92400e;
    }

    /* ============================================
       Results Display
       ============================================ */

    .results-container {
        margin-top: var(--space-4);
    }

    .results-header {
        color: var(--gray-900);
        font-size: var(--text-2xl);
        font-weight: 700;
        margin-bottom: var(--space-4);
        padding-bottom: var(--space-3);
        border-bottom: 2px solid var(--gray-200);
    }

    .stream-text {
        white-space: pre-wrap;
        font-family: var(--font-base);
        line-height: 1.7;
        font-size: var(--text-base);
        color: var(--gray-700);
    }

    /* ============================================
       Study Cards - Professional Template
       ============================================ */

    .study-card {
        background: var(--white);
        border: 1px solid var(--gray-200);
        border-left: 4px solid var(--primary);
        border-radius: var(--radius-lg);
        padding: var(--space-4);
        margin-bottom: var(--space-4);
        box-shadow: var(--shadow-sm);
        transition: all 200ms ease;
        cursor: pointer;
    }

    .study-card:hover {
        border-left-color: var(--accent);
        box-shadow: var(--shadow-md);
        transform: translateY(-2px);
    }

    .study-card-header {
        display: flex;
        justify-content: flex-start;
        align-items: center;
        margin-bottom: var(--space-3);
        padding-bottom: var(--space-2);
    }

    .study-nct {
        background: var(--primary);
        color: var(--white) !important;
        padding: 0.5rem 1rem;
        border-radius: var(--radius-sm);
        font-size: var(--text-base);
        font-weight: 700;
        letter-spacing: 0.1em;
        text-decoration: none !important;
        display: inline-block;
        transition: all 200ms ease;
        border: 2px solid var(--primary);
        text-transform: uppercase;
    }

    .study-nct:hover {
        background: var(--primary-dark);
        border-color: var(--primary-dark);
        color: var(--white) !important;
        text-decoration: none !important;
        transform: translateY(-1px);
        box-shadow: var(--shadow-sm);
    }

    .study-nct:visited {
        color: var(--white) !important;
    }

    .study-title {
        color: var(--gray-900);
        font-size: var(--text-xl);
        font-weight: 600;
        line-height: 1.4;
        margin-bottom: var(--space-2);
    }

    .study-badges {
        display: flex;
        flex-wrap: wrap;
        gap: var(--space-2);
        margin-bottom: var(--space-3);
    }

    .study-badge {
        display: inline-flex;
        align-items: center;
        padding: 0.375rem 0.75rem;
        border-radius: var(--radius-sm);
        font-size: var(--text-xs);
        font-weight: 600;
        letter-spacing: 0.025em;
        text-transform: uppercase;
    }

    .badge-status-recruiting {
        background: #d1fae5;
        color: #065f46;
    }

    .badge-status-active {
        background: #dbeafe;
        color: #1e40af;
    }

    .badge-status-completed {
        background: var(--gray-200);
        color: var(--gray-700);
    }

    .badge-status-other {
        background: var(--gray-100);
        color: var(--gray-600);
    }

    .badge-phase {
        background: #fef3c7;
        color: #92400e;
    }

    .study-detail-section {
        margin-bottom: var(--space-3);
    }

    .study-detail-label {
        color: var(--gray-500);
        font-size: var(--text-sm);
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        margin-bottom: var(--space-1);
    }

    .study-detail-content {
        color: var(--gray-700);
        font-size: var(--text-base);
        line-height: 1.6;
    }

    .study-summary {
        color: var(--gray-800);
        font-size: var(--text-base);
        line-height: 1.7;
        padding: var(--space-3);
        background: var(--gray-50);
        border-radius: var(--radius-md);
        margin-top: var(--space-3);
    }

    .studies-count {
        color: var(--gray-600);
        font-size: var(--text-sm);
        font-weight: 500;
        margin-bottom: var(--space-3);
        padding: var(--space-2) var(--space-3);
        background: var(--gray-100);
        border-radius: var(--radius-sm);
        display: inline-block;
    }

    /* ============================================
       Tool Execution Card
       ============================================ */

    .tool-card {
        background: var(--gray-50);
        border: 1px solid var(--gray-200);
        border-radius: var(--radius-md);
        padding: var(--space-3);
        margin-bottom: var(--space-2);
        font-family: var(--font-mono);
        font-size: var(--text-sm);
    }

    .tool-name {
        color: var(--primary);
        font-weight: 600;
        margin-bottom: var(--space-1);
    }

    .tool-input {
        color: var(--gray-600);
        font-size: var(--text-xs);
    }

    /* ============================================
       Sidebar Styling
       ============================================ */

    .css-1d391kg, [data-testid="stSidebar"] {
        background-color: var(--white);
        border-right: 1px solid var(--gray-200);
    }

    .css-1d391kg h2, [data-testid="stSidebar"] h2 {
        color: var(--gray-900);
        font-weight: 700;
        font-size: var(--text-xl);
    }

    /* ============================================
       Expander (Accordion) Styling - Professional Design
       ============================================ */

    /* Accordion header */
    .streamlit-expanderHeader {
        background-color: var(--white) !important;
        border: 1px solid var(--gray-300) !important;
        border-radius: var(--radius-md) !important;
        font-weight: 600 !important;
        color: var(--gray-800) !important;
        padding: var(--space-3) var(--space-4) !important;
        font-size: var(--text-base) !important;
        transition: all 200ms ease !important;
        box-shadow: var(--shadow-xs) !important;
    }

    .streamlit-expanderHeader:hover {
        background-color: var(--gray-50) !important;
        border-color: var(--primary) !important;
        box-shadow: var(--shadow-sm) !important;
    }

    /* Accordion header icon */
    .streamlit-expanderHeader svg {
        color: var(--primary) !important;
        width: 1.25rem !important;
        height: 1.25rem !important;
    }

    /* Accordion content */
    .streamlit-expanderContent {
        border: 1px solid var(--gray-300) !important;
        border-top: none !important;
        background-color: var(--white) !important;
        border-radius: 0 0 var(--radius-md) var(--radius-md) !important;
        padding: var(--space-4) !important;
        margin-top: -1px !important;
    }

    /* Styling for the content inside accordion */
    div[data-testid="stExpander"] {
        margin-bottom: var(--space-4);
        background: transparent;
    }

    /* When expanded, adjust header border radius */
    div[data-testid="stExpander"][aria-expanded="true"] .streamlit-expanderHeader {
        border-radius: var(--radius-md) var(--radius-md) 0 0 !important;
    }

    /* Content wrapper inside accordion */
    .accordion-content-wrapper {
        font-family: var(--font-base);
        line-height: 1.7;
        color: var(--gray-700);
    }

    .accordion-content-wrapper h1,
    .accordion-content-wrapper h2,
    .accordion-content-wrapper h3 {
        color: var(--gray-900);
        margin-top: var(--space-3);
        margin-bottom: var(--space-2);
    }

    .accordion-content-wrapper p {
        margin-bottom: var(--space-2);
    }

    .accordion-content-wrapper ul,
    .accordion-content-wrapper ol {
        margin-left: var(--space-4);
        margin-bottom: var(--space-2);
    }

    .accordion-content-wrapper code {
        background: var(--gray-100);
        padding: 0.125rem 0.375rem;
        border-radius: var(--radius-sm);
        font-size: 0.9em;
        font-family: var(--font-mono);
        color: var(--primary-dark);
    }

    .accordion-content-wrapper pre {
        background: var(--gray-100);
        padding: var(--space-3);
        border-radius: var(--radius-md);
        overflow-x: auto;
        margin-bottom: var(--space-3);
    }

    .accordion-content-wrapper pre code {
        background: transparent;
        padding: 0;
    }

    /* ============================================
       Accessibility & Interactions
       ============================================ */

    button:focus-visible,
    input:focus-visible,
    textarea:focus-visible,
    select:focus-visible {
        outline: 2px solid var(--primary);
        outline-offset: 2px;
    }

    /* Link styling - ensure visibility and contrast */
    a {
        color: var(--primary);
        text-decoration: underline;
        text-decoration-color: rgba(13, 115, 119, 0.3);
        text-underline-offset: 0.2em;
        transition: all 200ms ease;
        font-weight: 500;
    }

    a:hover {
        color: var(--primary-dark);
        text-decoration-color: var(--primary-dark);
    }

    a:visited {
        color: #0a5b5e;
    }

    /* Ensure links in markdown content are visible */
    .stream-text a,
    .stMarkdown a {
        color: var(--primary) !important;
        text-decoration: underline !important;
        font-weight: 500 !important;
    }

    .stream-text a:hover,
    .stMarkdown a:hover {
        color: var(--accent) !important;
        text-decoration-color: var(--accent) !important;
    }

    /* Respect reduced motion preference (WCAG 3.0) */
    @media (prefers-reduced-motion: reduce) {
        *,
        *::before,
        *::after {
            animation-duration: 0.01ms !important;
            animation-iteration-count: 1 !important;
            transition-duration: 0.01ms !important;
        }
    }

    /* ============================================
       Alert Messages
       ============================================ */

    .stAlert {
        border-radius: var(--radius-md);
        border-left-width: 4px;
    }

    /* Success alert */
    div[data-baseweb="notification"][kind="success"] {
        background-color: #d1fae5;
        border-left-color: var(--success);
    }

    /* Info alert */
    div[data-baseweb="notification"][kind="info"] {
        background-color: #dbeafe;
        border-left-color: var(--info);
    }

    /* Warning alert */
    div[data-baseweb="notification"][kind="warning"] {
        background-color: #fef3c7;
        border-left-color: var(--warning);
    }

    /* Error alert */
    div[data-baseweb="notification"][kind="error"] {
        background-color: #fee2e2;
        border-left-color: var(--danger);
    }
    </style>
""", unsafe_allow_html=True)


# Initialize Anthropic client
@st.cache_resource
def get_anthropic_client():
    api_key = os.getenv('ANTHROPIC_API_KEY')
    if not api_key:
        st.error("Configuration Error: ANTHROPIC_API_KEY not found in environment variables")
        st.stop()
    try:
        return anthropic.Anthropic(api_key=api_key)
    except Exception as e:
        st.error(f"Initialization Error: Failed to initialize Anthropic client - {str(e)}")
        st.stop()


@st.cache_resource
def get_skill_registry():
    """Initialize skill registry with all skills."""
    return SkillRegistry.create_with_defaults()


def get_agent_executor(client, registry):
    """Initialize agent executor."""
    return AgentExecutor(
        client=client,
        registry=registry,
        model="claude-sonnet-4-20250514",
        max_tokens=4096,
        max_iterations=10
    )


def render_tool_execution(tool_name: str, tool_input: dict):
    """Render tool execution details in the UI."""
    input_summary = ", ".join(f"{k}={v}" for k, v in tool_input.items() if v)
    st.markdown(f"""
    <div class="tool-card">
        <div class="tool-name">Tool: {tool_name}</div>
        <div class="tool-input">{input_summary}</div>
    </div>
    """, unsafe_allow_html=True)


def render_study_card(study: dict):
    """Render a study card for a clinical trial."""
    nct_id = study.get("nct_id", "N/A")
    title = study.get("title", "No title available")
    status = study.get("status", "Not specified")
    if status:
        status = status.upper()

    phase = study.get("phase", "Not specified")
    if isinstance(phase, list):
        phase = ", ".join(phase) if phase else "N/A"

    conditions = study.get("conditions", [])
    if isinstance(conditions, list):
        conditions = ", ".join(conditions) if conditions else "Not specified"

    interventions = study.get("interventions", [])
    if isinstance(interventions, list):
        interventions = ", ".join(interventions) if interventions else "Not specified"

    summary = study.get("brief_summary", "") or study.get("summary", "No summary available")
    # Truncate long summaries
    if len(summary) > 500:
        summary = summary[:500] + "..."

    study_url = study.get("url") or f"https://clinicaltrials.gov/study/{nct_id}"

    # Escape HTML in text fields to prevent injection
    title = str(title).replace("<", "&lt;").replace(">", "&gt;")
    conditions = str(conditions).replace("<", "&lt;").replace(">", "&gt;")
    interventions = str(interventions).replace("<", "&lt;").replace(">", "&gt;")
    summary = str(summary).replace("<", "&lt;").replace(">", "&gt;")

    # Determine status badge class
    status_class = "badge-status-other"
    if "RECRUITING" in status:
        status_class = "badge-status-recruiting"
    elif "ACTIVE" in status:
        status_class = "badge-status-active"
    elif "COMPLETED" in status:
        status_class = "badge-status-completed"

    # Build study card HTML
    study_card_html = f"""
    <div class="study-card" onclick="window.open('{study_url}', '_blank')">
        <div class="study-card-header">
            <a href="{study_url}" target="_blank" class="study-nct" onclick="event.stopPropagation()">
                {nct_id}
            </a>
        </div>
        <h3 class="study-title">{title}</h3>
        <div class="study-badges">
            <span class="study-badge {status_class}">{status}</span>
            <span class="study-badge badge-phase">{phase}</span>
        </div>
        <div class="study-detail-section">
            <div class="study-detail-label">Conditions</div>
            <div class="study-detail-content">{conditions}</div>
        </div>
        <div class="study-detail-section">
            <div class="study-detail-label">Interventions</div>
            <div class="study-detail-content">{interventions}</div>
        </div>
        <div class="study-summary">{summary}</div>
    </div>
    """
    st.markdown(study_card_html, unsafe_allow_html=True)


def extract_studies_from_tool_results(tool_results):
    """Extract study data from tool execution results."""
    all_studies = []
    for tr in tool_results:
        if not tr.success:
            continue
        result = tr.result
        if isinstance(result, dict):
            # Handle search results
            if "studies" in result:
                all_studies.extend(result["studies"])
            # Handle single study details
            elif "nct_id" in result:
                all_studies.append(result)
    return all_studies


# Main app
def main():
    # Header
    st.markdown('<div class="app-badge">Agentic AI-Powered Research</div>', unsafe_allow_html=True)
    st.title("Clinical Trials Explorer")
    st.markdown('<p class="subtitle">Intelligent search interface for ClinicalTrials.gov database using Claude tool use</p>', unsafe_allow_html=True)
    st.markdown("---")

    # Initialize components
    client = get_anthropic_client()
    registry = get_skill_registry()
    agent = get_agent_executor(client, registry)

    # Sidebar
    with st.sidebar:
        st.header("Search Configuration")

        st.markdown("""
        <div class="info-card">
            <h3>Agentic Architecture</h3>
            <p><strong>1. Query Input</strong><br/>Enter your search criteria in natural language</p>
            <p><strong>2. Tool Selection</strong><br/>Claude selects appropriate tools based on your query</p>
            <p><strong>3. API Execution</strong><br/>Real API calls to ClinicalTrials.gov</p>
            <p><strong>4. Result Synthesis</strong><br/>Claude analyzes and presents results</p>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("---")

        # Show available skills
        st.subheader("Available Skills")
        for skill in registry.get_all_skills():
            with st.expander(f"{skill.metadata.name} v{skill.metadata.version}"):
                st.markdown(skill.metadata.description)
                st.markdown("**Tools:**")
                for tool in skill.tools:
                    st.markdown(f"- `{tool.name}`")

        st.markdown("---")

        st.markdown('<div class="info-card"><h3>Example Queries</h3>', unsafe_allow_html=True)
        st.markdown("""
        **Search by Condition**
        - Recruiting trials for type 2 diabetes
        - Alzheimer's disease studies in New York

        **Search by Treatment Type**
        - Immunotherapy trials for melanoma
        - CAR-T cell therapy studies

        **Search by Trial Phase**
        - Phase 3 cancer trials in California

        **Search by Trial ID**
        - Get details for NCT04852770
        """)
        st.markdown('</div>', unsafe_allow_html=True)

    # Main content area
    st.markdown('<h2 class="section-header">Search Database</h2>', unsafe_allow_html=True)

    # Query input
    user_query = st.text_area(
        "Query",
        placeholder="Example: Find recruiting immunotherapy trials for lung cancer in California",
        height=100,
        help="Describe your search criteria in natural language - Claude will select the appropriate tools",
        label_visibility="collapsed"
    )

    col1, col2 = st.columns([1, 5])
    with col1:
        search_button = st.button("Search Trials", type="primary", use_container_width=True)
    with col2:
        if st.button("Clear", use_container_width=True):
            st.rerun()

    # Process query
    if search_button and user_query:
        try:
            # Create container for results
            response_container = st.container()

            with response_container:
                st.markdown('<div class="results-container">', unsafe_allow_html=True)
                st.markdown('<h2 class="results-header">Search Results</h2>', unsafe_allow_html=True)

                # Placeholders for progress
                progress_placeholder = st.empty()
                tool_placeholder = st.empty()

                # Collect all tool results for study extraction
                all_tool_results = []
                final_text = ""

                # Run the agent
                with st.spinner("Claude is processing your query..."):
                    for step, response in enumerate(agent.run(user_query)):
                        if not response.is_final:
                            # Show intermediate tool execution
                            progress_placeholder.info(f"Step {step + 1}: Executing {len(response.tool_calls)} tool(s)...")

                            with tool_placeholder.container():
                                for tc in response.tool_calls:
                                    render_tool_execution(tc['name'], tc['input'])

                            # Collect tool results
                            all_tool_results.extend(response.tool_results)
                        else:
                            progress_placeholder.empty()
                            final_text = response.text

                # Show Claude's analysis in a collapsed accordion
                if final_text:
                    with st.expander("AI Analysis & Response", expanded=False):
                        st.markdown('<div class="accordion-content-wrapper">', unsafe_allow_html=True)
                        st.markdown(final_text)
                        st.markdown('</div>', unsafe_allow_html=True)

                st.markdown('<hr style="margin: 2rem 0; border: none; border-top: 1px solid var(--gray-200);">', unsafe_allow_html=True)

                # Extract and display studies from tool results
                studies = extract_studies_from_tool_results(all_tool_results)

                if studies:
                    st.markdown(f'<div class="studies-count">Found {len(studies)} clinical trial{"s" if len(studies) != 1 else ""}</div>', unsafe_allow_html=True)

                    for study in studies:
                        render_study_card(study)

                st.markdown('</div>', unsafe_allow_html=True)
                st.success("Search completed successfully")

        except Exception as e:
            st.error(f"Search failed: {str(e)}")
            st.markdown("""
            <div class="info-card">
            <h3>Troubleshooting</h3>
            <p><strong>Common Causes:</strong></p>
            <ul>
            <li>Invalid or expired Anthropic API key</li>
            <li>API rate limit reached (verify usage at console.anthropic.com)</li>
            <li>Network connectivity issues</li>
            <li>ClinicalTrials.gov API temporarily unavailable</li>
            </ul>
            <p><strong>Recommended Actions:</strong></p>
            <ol>
            <li>Verify API key configuration in .env file</li>
            <li>Check API usage limits and quotas</li>
            <li>Retry request after brief delay</li>
            </ol>
            </div>
            """, unsafe_allow_html=True)

    elif search_button and not user_query:
        st.warning("Please enter a search query to continue")

    else:
        # Welcome message
        st.info("Enter your search query above to find relevant clinical studies")

        st.markdown("---")

        st.markdown("""
        <div class="info-card">
        <h3>About This Application</h3>
        <p>This application uses an <strong>agentic architecture</strong> where Claude has access to tools that make real API calls to ClinicalTrials.gov.</p>

        <p><strong>How It Works</strong></p>
        <ul>
        <li><strong>Tool Use:</strong> Claude selects and calls appropriate tools based on your query</li>
        <li><strong>Real Data:</strong> Tools execute actual API calls to ClinicalTrials.gov</li>
        <li><strong>Iterative:</strong> Claude can make multiple tool calls to refine results</li>
        <li><strong>Verified:</strong> Results come from live API data, not generated text</li>
        </ul>

        <p><strong>Available Tools</strong></p>
        <ul>
        <li><code>search_studies</code> - Search trials by condition, intervention, location, status</li>
        <li><code>get_study_details</code> - Get detailed information for a specific trial</li>
        <li><code>search_all_results</code> - Paginated search for comprehensive results</li>
        </ul>

        <p><strong>Data Source</strong></p>
        <p>ClinicalTrials.gov is a comprehensive database of privately and publicly funded clinical studies conducted worldwide. Maintained by the U.S. National Library of Medicine (NLM), National Institutes of Health.</p>
        </div>
        """, unsafe_allow_html=True)


if __name__ == "__main__":
    main()
