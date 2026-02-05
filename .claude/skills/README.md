# Clinical Trials Claude Skill

This directory contains the ClinicalTrials.gov database skill that enables Claude to query clinical trials conversationally.

## What is this?

The ClinicalTrials.gov skill provides Claude with knowledge about:
- How to search for clinical trials by condition, drug, location, status
- How to retrieve detailed trial information
- Best practices for querying the API
- Helper functions for common tasks

## How to Use

### Conversational Queries with Claude

You can now ask Claude questions like:

- "Find recruiting clinical trials for type 2 diabetes"
- "Show me Phase 3 cancer trials in California"
- "What trials are testing Pembrolizumab for lung cancer?"
- "Get details for NCT04852770"
- "Find completed Alzheimer's trials with results"

Claude will use the skill documentation to query the ClinicalTrials.gov API and provide formatted results.

### Available Helper Script

The skill includes a Python helper script at:
```
.claude/skills/clinicaltrials-database/scripts/query_clinicaltrials.py
```

This provides functions for:
- `search_studies()` - Search with various filters
- `get_study_details()` - Get full trial information
- `search_with_all_results()` - Auto-paginate through all results
- `extract_study_summary()` - Extract key information

### Example Conversational Usage

**User:** "Find recruiting diabetes trials"

**Claude will:**
1. Use the skill knowledge to construct the API query
2. Query ClinicalTrials.gov API v2
3. Parse and format the results
4. Present trial information clearly

**User:** "Show me details for NCT04852770"

**Claude will:**
1. Retrieve the specific trial by NCT ID
2. Extract eligibility criteria, locations, interventions
3. Present a comprehensive summary

## Integration with Streamlit App

You also have a Streamlit web app at `streamlit_app/app.py` that provides a visual interface for searching trials. Use whichever approach fits your workflow:

- **Streamlit App**: Visual web interface for browsing and filtering
- **Claude Skill**: Conversational queries and quick lookups

## Skill Files

- `SKILL.md` - Complete documentation and usage guide
- `scripts/query_clinicaltrials.py` - Python helper functions
- `references/` - API reference documentation
