"""
Vercel Serverless Function for Trial Comparison

Accepts 2-3 NCT IDs, fetches full details for each,
and uses Claude to generate a structured comparison.
"""

from http.server import BaseHTTPRequestHandler
import json
import os

from .shared import (
    execute_get_study_details,
    send_json_response,
    handle_cors_preflight,
    read_request_body,
    get_api_key,
    get_anthropic_client,
    COMPARE_SYSTEM_PROMPT,
)


class handler(BaseHTTPRequestHandler):
    def do_POST(self):
        try:
            data = read_request_body(self)
            nct_ids = data.get("nct_ids", [])

            if not nct_ids or len(nct_ids) < 2:
                send_json_response(self, 400, {
                    "error": "At least 2 NCT IDs are required for comparison"
                })
                return

            if len(nct_ids) > 4:
                send_json_response(self, 400, {
                    "error": "Maximum 4 trials can be compared at once"
                })
                return

            api_key = get_api_key()
            if not api_key:
                send_json_response(self, 200, {
                    "error": "Comparison requires ANTHROPIC_API_KEY",
                    "success": False
                })
                return

            # Fetch details for each trial
            trials_data = []
            errors = []
            for nct_id in nct_ids:
                result = execute_get_study_details(nct_id)
                if "error" in result:
                    errors.append(f"{nct_id}: {result['error']}")
                else:
                    trials_data.append(result)

            if len(trials_data) < 2:
                send_json_response(self, 200, {
                    "error": f"Could not fetch enough trial details. Errors: {'; '.join(errors)}",
                    "success": False
                })
                return

            # Build comparison prompt with trial data
            trials_text = ""
            for i, trial in enumerate(trials_data, 1):
                eligibility = trial.get("eligibility", {})
                enrollment = trial.get("enrollment", {})
                trials_text += f"""
--- Trial {i}: {trial.get('nct_id')} ---
Title: {trial.get('title')}
Status: {trial.get('status')}
Phase: {trial.get('phase')}
Conditions: {', '.join(trial.get('conditions', []))}
Interventions: {', '.join(trial.get('interventions', []))}
Enrollment: {enrollment.get('count', 'N/A')} ({enrollment.get('type', 'N/A')})
Eligibility - Age: {eligibility.get('min_age', 'N/A')} to {eligibility.get('max_age', 'N/A')}
Eligibility - Gender: {eligibility.get('gender', 'N/A')}
Locations: {trial.get('total_locations', 0)} sites
Sponsor: {json.dumps(trial.get('sponsors', {}), default=str)[:200]}
Brief Summary: {(trial.get('brief_summary') or '')[:500]}
Eligibility Criteria: {(eligibility.get('criteria') or '')[:1000]}
"""

            comparison_query = f"Compare these {len(trials_data)} clinical trials:\n{trials_text}"

            # Call Claude for comparison
            try:
                client = get_anthropic_client(api_key)
                response = client.messages.create(
                    model="claude-sonnet-4-20250514",
                    max_tokens=4096,
                    system=COMPARE_SYSTEM_PROMPT,
                    messages=[{"role": "user", "content": comparison_query}]
                )

                comparison_text = ""
                for block in response.content:
                    if hasattr(block, 'text'):
                        comparison_text = block.text

                # Try to parse as JSON for structured comparison
                comparison_data = None
                try:
                    # Extract JSON if wrapped in markdown code block
                    json_text = comparison_text
                    if '```json' in json_text:
                        json_text = json_text.split('```json')[1].split('```')[0].strip()
                    elif '```' in json_text:
                        json_text = json_text.split('```')[1].split('```')[0].strip()
                    comparison_data = json.loads(json_text)
                except (json.JSONDecodeError, IndexError):
                    # If not valid JSON, use raw text
                    comparison_data = {
                        "comparison_table": [],
                        "narrative": comparison_text
                    }

                send_json_response(self, 200, {
                    "success": True,
                    "comparison": comparison_data,
                    "trials_data": trials_data,
                    "nct_ids": [t.get("nct_id") for t in trials_data],
                    "errors": errors if errors else None
                })

            except Exception as e:
                send_json_response(self, 200, {
                    "error": f"Comparison analysis failed: {str(e)}",
                    "success": False,
                    "trials_data": trials_data
                })

        except Exception as e:
            send_json_response(self, 500, {"error": str(e), "success": False})

    def do_OPTIONS(self):
        handle_cors_preflight(self)
