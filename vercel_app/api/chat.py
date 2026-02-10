"""
Vercel Serverless Function for Multi-Turn Chat

Accepts conversation history and a new message, runs Claude agent with
full context, and returns the response with updated history.
"""

from http.server import BaseHTTPRequestHandler

from .shared import (
    run_claude_agent,
    send_json_response,
    handle_cors_preflight,
    read_request_body,
    get_api_key,
    CHAT_SYSTEM_PROMPT,
)


class handler(BaseHTTPRequestHandler):
    def do_POST(self):
        try:
            data = read_request_body(self)
            query = data.get("query", "")
            conversation_history = data.get("conversation_history", None)

            if not query:
                send_json_response(self, 400, {"error": "Query is required"})
                return

            api_key = get_api_key()
            if not api_key:
                send_json_response(self, 200, {
                    "error": "Chat requires ANTHROPIC_API_KEY",
                    "success": False
                })
                return

            result = run_claude_agent(
                query=query,
                api_key=api_key,
                system_prompt=CHAT_SYSTEM_PROMPT,
                max_iterations=5,
                conversation_history=conversation_history
            )

            result["original_query"] = query
            send_json_response(self, 200, result)

        except Exception as e:
            send_json_response(self, 500, {"error": str(e), "success": False})

    def do_OPTIONS(self):
        handle_cors_preflight(self)
