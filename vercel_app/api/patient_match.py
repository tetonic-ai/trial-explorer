"""
Vercel Serverless Function for Patient-Trial Matching

Accepts a patient summary, uses Claude to extract criteria,
search for matching trials, and assess eligibility fit.
"""

from http.server import BaseHTTPRequestHandler

from .shared import (
    run_claude_agent,
    send_json_response,
    handle_cors_preflight,
    read_request_body,
    get_api_key,
    PATIENT_MATCH_SYSTEM_PROMPT,
)


class handler(BaseHTTPRequestHandler):
    def do_POST(self):
        try:
            data = read_request_body(self)
            patient_summary = data.get("patient_summary", "")

            if not patient_summary:
                send_json_response(self, 400, {
                    "error": "Patient summary is required"
                })
                return

            api_key = get_api_key()
            if not api_key:
                send_json_response(self, 200, {
                    "error": "Patient matching requires ANTHROPIC_API_KEY",
                    "success": False
                })
                return

            # Build the patient matching prompt
            match_query = f"""Find clinical trials that match this patient profile and assess eligibility:

Patient Summary:
{patient_summary}

Instructions:
1. First, extract the key criteria from the patient summary (cancer type, stage, biomarkers, prior treatments, age, gender, location, performance status)
2. Search for recruiting clinical trials matching these criteria
3. For the most relevant trials (up to 5), use get_study_details to check eligibility criteria
4. For each trial, assess the patient's eligibility fit level:
   - "likely_eligible": Patient clearly meets the major inclusion criteria and doesn't meet any obvious exclusion criteria
   - "possibly_eligible": Some criteria match but there's ambiguity or missing information
   - "likely_ineligible": Patient clearly doesn't meet one or more major criteria

Present your findings with the fit level and a brief explanation for each trial."""

            result = run_claude_agent(
                query=match_query,
                api_key=api_key,
                system_prompt=PATIENT_MATCH_SYSTEM_PROMPT,
                max_iterations=8  # More iterations needed for search + detail lookups
            )

            result["patient_summary"] = patient_summary
            send_json_response(self, 200, result)

        except Exception as e:
            send_json_response(self, 500, {"error": str(e), "success": False})

    def do_OPTIONS(self):
        handle_cors_preflight(self)
