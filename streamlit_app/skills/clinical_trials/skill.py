"""Clinical trials skill implementation."""

from typing import List

from skills.base import BaseSkill, SkillMetadata, ToolDefinition
from .tools import (
    search_studies_tool,
    get_study_details_tool,
    search_all_results_tool
)


class ClinicalTrialsSkill(BaseSkill):
    """Skill for querying ClinicalTrials.gov database.

    This skill provides tools to search for clinical trials by condition,
    intervention, location, sponsor, and status. It also allows retrieving
    detailed information about specific trials by NCT ID.
    """

    @property
    def metadata(self) -> SkillMetadata:
        return SkillMetadata(
            name="clinical_trials",
            version="1.0.0",
            description="Query ClinicalTrials.gov via API v2. Search trials by condition, drug, location, status, or phase. Retrieve trial details by NCT ID.",
            author="K-Dense Inc.",
            rate_limit=50  # ~50 requests per minute
        )

    @property
    def tools(self) -> List[ToolDefinition]:
        return [
            search_studies_tool(),
            get_study_details_tool(),
            search_all_results_tool()
        ]

    def get_system_context(self) -> str:
        return """You have access to the ClinicalTrials.gov database through three tools:

1. **search_studies**: Search for clinical trials by condition, intervention, location, sponsor, and status
   - Use this for initial searches and when you need a small number of results
   - Returns trial summaries with NCT ID, title, status, phase, conditions, and interventions
   - Supports `term` for general full-text search across all fields

2. **get_study_details**: Get detailed information about a specific trial by NCT ID
   - Use this when you need comprehensive information about a particular trial
   - Returns eligibility criteria, all locations, detailed descriptions, sponsors

3. **search_all_results**: Search with automatic pagination for more comprehensive results
   - Use this when you need more than 10 results or for landscape surveys
   - Limited to 200 results to respect API rate limits
   - Supports all the same filters as search_studies (condition, intervention, term, location, sponsor, status)

**Search Strategy:**
- Use `condition` for diseases: "breast cancer", "non-small cell lung cancer", "germ cell tumor"
- Use `intervention` for drugs/treatments: "pembrolizumab", "nivolumab", "CAR-T"
- Use `term` for general queries that span multiple fields: "personalized cancer vaccine", "ctDNA-guided therapy"
- Combine fields for precision: condition="bladder cancer" + intervention="pembrolizumab" + status="RECRUITING"
- For broad landscape surveys, use search_all_results with max_results=50-200
- When user asks about a specific trial, use get_study_details with the NCT ID
- For comparing trials, fetch details for each trial individually

**Oncology-Specific Tips:**
- Cancer trials often use specific terminology: "neoadjuvant", "adjuvant", "metastatic", "locally advanced"
- Phase 1/2 trials are common in oncology — don't filter too aggressively on phase
- Biomarker-specific trials (PD-L1, HER2, BRCA, MSI-H) can be found via the intervention or term fields
- Combination therapies are common — search for one drug at a time if combination search returns few results

**Important Guidelines:**
- Always include clickable links to trials: https://clinicaltrials.gov/study/{NCT_ID}
- Validate that results match the user's criteria before presenting
- For status filters: RECRUITING means currently accepting participants
- Be aware of the ~50 requests/minute rate limit
- When combining criteria (e.g., condition + intervention), ensure results match ALL criteria
- If a search returns partial results due to rate limiting, present what was retrieved and note it

**Presenting Results:**
- Lead with the most relevant trials
- Include: NCT ID (as link), title, status, phase, conditions, interventions, and brief summary
- Highlight key eligibility criteria when relevant
- Note if there are more results available
- Group results logically (e.g., by phase, by intervention type) for landscape surveys"""
