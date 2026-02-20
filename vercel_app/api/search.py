"""
Vercel Serverless Function for Clinical Trials Search

Supports two modes:
1. Claude Agentic Mode - Uses Claude's tool use to parse queries intelligently
2. Basic Keyword Mode - Uses regex/keyword extraction for faster, simpler parsing
"""

from http.server import BaseHTTPRequestHandler
import json
import os

from .shared import (
    extract_search_params_basic,
    execute_search,
    run_claude_agent,
    send_json_response,
    handle_cors_preflight,
    read_request_body,
    get_api_key,
    SEARCH_SYSTEM_PROMPT,
)


class handler(BaseHTTPRequestHandler):
    def do_POST(self):
        try:
            data = read_request_body(self)
            query = data.get("query", "")
            mode = data.get("mode", "basic")
            page_token = data.get("page_token", None)

            if not query:
                send_json_response(self, 400, {"error": "Query is required"})
                return

            if mode == "claude":
                api_key = get_api_key()
                if not api_key:
                    send_json_response(self, 200, {
                        "error": "Claude mode requires ANTHROPIC_API_KEY",
                        "success": False
                    })
                    return

                result = run_claude_agent(query, api_key, system_prompt=SEARCH_SYSTEM_PROMPT)
                result["original_query"] = query
                send_json_response(self, 200, result)
            else:
                search_params = extract_search_params_basic(query)
                result = execute_search(
                    condition=search_params['condition'],
                    intervention=search_params['intervention'],
                    location=search_params['location'],
                    status=search_params['status'],
                    page_token=page_token
                )

                send_json_response(self, 200, {
                    "success": True,
                    "studies": result.get("studies", []),
                    "total": len(result.get("studies", [])),
                    "total_count": result.get("total_count", 0),
                    "has_more": result.get("has_more", False),
                    "next_page_token": result.get("next_page_token"),
                    "search_params": search_params,
                    "original_query": query,
                    "mode": "basic",
                    "broad_query": search_params.get("broad_query", False)
                })

        except Exception as e:
            send_json_response(self, 500, {"error": str(e), "success": False})

    def do_OPTIONS(self):
        handle_cors_preflight(self)
