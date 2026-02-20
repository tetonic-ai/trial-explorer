"""
Vercel Serverless Function for Patient-Trial Matching

Accepts a patient summary, extracts search criteria using keyword matching,
and searches ClinicalTrials.gov for matching recruiting trials.
No Claude API required - uses the same keyword extraction as basic search.
"""

from http.server import BaseHTTPRequestHandler

from .shared import (
    extract_search_params_basic,
    execute_search,
    send_json_response,
    handle_cors_preflight,
    read_request_body,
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

            # Extract search parameters from patient summary using keyword matching
            search_params = extract_search_params_basic(patient_summary)

            # Always filter to recruiting trials for patient matching
            search_params['status'] = search_params.get('status') or 'RECRUITING'

            # Execute search against ClinicalTrials.gov
            result = execute_search(
                condition=search_params.get('condition'),
                intervention=search_params.get('intervention'),
                location=search_params.get('location'),
                status=search_params['status'],
            )

            send_json_response(self, 200, {
                "success": True,
                "studies": result.get("studies", []),
                "total": len(result.get("studies", [])),
                "total_count": result.get("total_count", 0),
                "search_params": search_params,
                "patient_summary": patient_summary,
                "mode": "keyword",
            })

        except Exception as e:
            send_json_response(self, 500, {"error": str(e), "success": False})

    def do_OPTIONS(self):
        handle_cors_preflight(self)
