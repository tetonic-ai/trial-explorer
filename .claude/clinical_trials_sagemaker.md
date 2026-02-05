# Clinical Trials Explorer - SageMaker Setup

## Running on AWS SageMaker

### ⚠️ IMPORTANT: Always Use Port 8502

This app **MUST** run on port **8502** (not 8501).

### Command to Start App
```bash
streamlit run streamlit_app/app.py --server.port 8502 --server.address 0.0.0.0 --server.headless true
```

### Access URL
The app displays at:
```
https://2klvpzdbn5o77yc.studio.us-west-2.sagemaker.aws/jupyterlab/default/proxy/8502/
```

**Note:** Port 8502 is the designated port for this Clinical Trials Explorer app.

## Important Requirements

### Hyperlinks to Clinical Trials

**CRITICAL:** Claude must ALWAYS provide validated hyperlinks for every clinical trial in the results.

**Format:**
```
[NCT_ID](https://clinicaltrials.gov/study/NCT_ID)
```

**Example:**
```
[NCT04852770](https://clinicaltrials.gov/study/NCT04852770)
```

This is mandatory for every trial result to ensure users can directly access the trial details on ClinicalTrials.gov.

## Project Structure
```
clinical-trials-explorer/
├── streamlit_app/
│   ├── app.py              # Main Streamlit application
│   └── requirements.txt    # Streamlit dependencies
└── .claude/
    └── clinical_trials_sagemaker.md  # This file
```

## Features
- Free text search for clinical trials
- Filter by recruitment status
- Adjustable result counts (10-100)
- Detailed trial cards with expandable sections
- CSV export functionality
- Real-time data from ClinicalTrials.gov API v2

## API Details
- **Endpoint:** https://clinicaltrials.gov/api/v2/studies
- **Rate Limit:** ~50 requests/minute
- **Authentication:** None required (public API)

## Dependencies
- streamlit: Web framework
- requests: API calls
- pandas: Data export

## Installation
```bash
pip install -r streamlit_app/requirements.txt
```
