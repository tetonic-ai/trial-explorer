# Clinical Trials Explorer

A comprehensive solution for searching and exploring clinical trials from ClinicalTrials.gov, featuring both a web interface and conversational Claude skill integration.

## 🎯 Two Ways to Search Clinical Trials

### 1. **Streamlit Web App** (Visual Interface)
A user-friendly web application for browsing and filtering trials.

### 2. **Claude Skill** (Conversational Queries)
Ask Claude questions about clinical trials conversationally using the integrated skill.

---

## 🌐 Streamlit Web App

### Access the App

**URL:**
```
https://2klvpzdbn5o77yc.studio.us-west-2.sagemaker.aws/jupyterlab/default/proxy/8501/
```

### Starting the App

```bash
streamlit run streamlit_app/app.py --server.port 8501 --server.address 0.0.0.0
```

### Features

- **Free Text Search**: Enter any condition, disease, or keyword
- **Status Filtering**: Filter by recruitment status (Recruiting, Completed, etc.)
- **Adjustable Results**: Display 10-100 trials
- **Detailed Cards**: Expandable sections for:
  - Brief summaries
  - Conditions
  - Interventions/treatments
  - Trial locations
  - Eligibility criteria
- **CSV Export**: Download results for offline analysis
- **Responsive Design**: Works on desktop and mobile

### Example Searches

- "diabetes"
- "breast cancer"
- "COVID-19"
- "Alzheimer's disease"
- "immunotherapy"

---

## 💬 Claude Skill (Conversational)

The Claude ClinicalTrials.gov skill is now integrated! You can ask Claude questions about clinical trials and it will use the skill to query the API and provide formatted results.

### How It Works

The skill is located at `.claude/skills/clinicaltrials-database/` and provides Claude with:
- Knowledge about the ClinicalTrials.gov API v2
- Helper functions for common queries
- Best practices for searching and filtering
- API response structure and data extraction methods

### Example Conversational Queries

Ask Claude questions like:

**Finding Trials:**
- "Find recruiting clinical trials for type 2 diabetes"
- "Show me Phase 3 cancer trials in California"
- "What trials are testing Pembrolizumab for lung cancer?"
- "Find completed Alzheimer's trials with results"

**Getting Details:**
- "Get details for NCT04852770"
- "Show me the eligibility criteria for NCT05153070"
- "What locations are recruiting for diabetes trials?"

**Complex Queries:**
- "Find Phase 2/3 immunotherapy trials for lung cancer in New York"
- "Show recruiting trials sponsored by the National Cancer Institute"
- "What are the most recently updated trials for rare diseases?"

### How Claude Uses the Skill

When you ask Claude about clinical trials, it will:

1. **Understand your query** - Parse what condition, status, location, etc. you're asking about
2. **Query the API** - Use the ClinicalTrials.gov API v2 with appropriate parameters
3. **Parse results** - Extract relevant information from the API response
4. **Format output** - Present the information clearly with NCT IDs, titles, summaries, etc.

### Direct Python Usage

You can also use the helper script directly:

```bash
cd .claude/skills/clinicaltrials-database
python3 scripts/query_clinicaltrials.py
```

Or import in your own Python code:

```python
from scripts.query_clinicaltrials import search_studies, get_study_details

# Search for trials
results = search_studies(
    condition="breast cancer",
    status="RECRUITING",
    page_size=10
)

# Get specific trial details
trial = get_study_details("NCT04852770")
```

---

## 📁 Project Structure

```
clinical-trials-explorer/
├── streamlit_app/
│   ├── app.py                    # Streamlit web application
│   └── requirements.txt          # Streamlit dependencies
├── .claude/
│   ├── skills/
│   │   └── clinicaltrials-database/
│   │       ├── SKILL.md          # Skill documentation
│   │       ├── scripts/
│   │       │   └── query_clinicaltrials.py  # Helper functions
│   │       └── references/       # API reference docs
│   └── clinical_trials_sagemaker.md  # SageMaker setup notes
├── requirements.txt              # Original Flask dependencies
└── README.md                     # This file
```

---

## 🚀 Quick Start

### Option 1: Use the Web App

1. Start the Streamlit server:
   ```bash
   streamlit run streamlit_app/app.py --server.port 8501 --server.address 0.0.0.0
   ```

2. Open your browser to:
   ```
   https://2klvpzdbn5o77yc.studio.us-west-2.sagemaker.aws/jupyterlab/default/proxy/8501/
   ```

3. Enter your search query and explore!

### Option 2: Ask Claude

Simply ask Claude questions about clinical trials in natural language:

> "Find recruiting trials for diabetes in California"

Claude will use the integrated skill to query ClinicalTrials.gov and provide results.

---

## 🔧 Technical Details

### API Information

- **Endpoint**: https://clinicaltrials.gov/api/v2/studies
- **Authentication**: None required (public API)
- **Rate Limit**: ~50 requests/minute
- **Formats**: JSON, CSV

### Skill Capabilities

The Claude skill supports:

1. **Search by Condition** - Find trials by disease/condition
2. **Search by Intervention** - Find trials testing specific drugs
3. **Geographic Search** - Filter by location
4. **Status Filtering** - Filter by recruitment status
5. **Detailed Retrieval** - Get full trial information by NCT ID
6. **Pagination** - Handle large result sets
7. **Data Export** - Export to CSV
8. **Information Extraction** - Parse eligibility, contacts, locations
9. **Combined Queries** - Multi-criteria searches

### Valid Status Values

- `RECRUITING` - Currently accepting participants
- `NOT_YET_RECRUITING` - Upcoming enrollment
- `ACTIVE_NOT_RECRUITING` - Ongoing but closed to new participants
- `COMPLETED` - Study concluded
- `TERMINATED` - Stopped prematurely
- `SUSPENDED` - Temporarily halted
- `WITHDRAWN` - Withdrawn prior to enrollment

---

## 📚 Resources

### Skill Documentation

- **Main Skill Doc**: `.claude/skills/clinicaltrials-database/SKILL.md`
- **Helper Functions**: `.claude/skills/clinicaltrials-database/scripts/query_clinicaltrials.py`
- **API Reference**: `.claude/skills/clinicaltrials-database/references/`

### Official Resources

- [ClinicalTrials.gov](https://clinicaltrials.gov)
- [API Documentation](https://clinicaltrials.gov/data-api/api)
- [K-Dense Scientific Skills](https://github.com/K-Dense-AI/claude-scientific-skills)

---

## 🎓 Example Use Cases

### Patient Matching
"Find recruiting trials for patients with stage 3 breast cancer in New York"

### Research Analysis
"Show me all Phase 3 Alzheimer's trials completed in the last year"

### Drug Development Tracking
"What trials are currently testing immunotherapy for lung cancer?"

### Geographic Analysis
"How many recruiting cancer trials are in California?"

### Trial Monitoring
"Get the latest status and results for NCT04852770"

---

## 💡 Tips

**For Web App:**
- Use specific search terms for better results
- Combine status filters to narrow results
- Export to CSV for further analysis

**For Claude Skill:**
- Be specific about what you're looking for
- Mention status (recruiting, completed, etc.) if relevant
- Ask for specific NCT IDs when you need detailed information
- You can ask follow-up questions to refine results

---

## 📄 License

This project integrates the Claude Scientific Skills from K-Dense Inc. and uses the public ClinicalTrials.gov API v2.

## 🤝 Credits

- **Skill Author**: K-Dense Inc.
- **API Provider**: ClinicalTrials.gov / U.S. National Library of Medicine
- **Skill Repository**: [claude-scientific-skills](https://github.com/K-Dense-AI/claude-scientific-skills)
