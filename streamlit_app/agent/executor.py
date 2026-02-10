"""Agent executor for agentic tool use with Claude."""

import json
from dataclasses import dataclass, field
from typing import Any, Dict, Generator, List, Optional

import anthropic

from agent.registry import SkillRegistry


@dataclass
class ToolExecutionResult:
    """Result of a tool execution.

    Attributes:
        tool_use_id: The ID from Claude's tool_use block
        tool_name: Name of the tool that was executed
        success: Whether execution succeeded
        result: The result data (if successful)
        error: Error message (if failed)
    """
    tool_use_id: str
    tool_name: str
    success: bool
    result: Any
    error: Optional[str] = None


@dataclass
class AgentResponse:
    """Response from the agent at each step.

    Attributes:
        text: Text content from Claude's response
        tool_calls: List of tool calls made in this step
        tool_results: Results from executing tools
        is_final: Whether this is the final response
        messages: Full conversation history for multi-turn support
    """
    text: str
    tool_calls: List[Dict[str, Any]]
    tool_results: List[ToolExecutionResult]
    is_final: bool
    messages: List[Dict[str, Any]] = field(default_factory=list)


class AgentExecutor:
    """Handles the agentic execution loop with Claude.

    The executor manages the conversation loop where Claude can call tools,
    receive results, and continue reasoning until it produces a final response.
    """

    def __init__(
        self,
        client: anthropic.Anthropic,
        registry: SkillRegistry,
        model: str = "claude-sonnet-4-20250514",
        max_tokens: int = 4096,
        max_iterations: int = 10
    ):
        """Initialize the agent executor.

        Args:
            client: Anthropic client instance
            registry: SkillRegistry containing available skills
            model: Model ID to use
            max_tokens: Maximum tokens per response
            max_iterations: Maximum tool use iterations before stopping
        """
        self.client = client
        self.registry = registry
        self.model = model
        self.max_tokens = max_tokens
        self.max_iterations = max_iterations

    def get_all_tools(self) -> List[Dict[str, Any]]:
        """Get all tool definitions in Anthropic format.

        Returns:
            List of tool definitions for the Anthropic API
        """
        tools = []
        for skill in self.registry.get_all_skills():
            for tool in skill.tools:
                tools.append(tool.to_anthropic_format())
        return tools

    def get_system_prompt(self) -> str:
        """Build system prompt from all skills.

        Returns:
            Combined system prompt with context from all skills
        """
        contexts = []
        for skill in self.registry.get_all_skills():
            contexts.append(f"## {skill.metadata.name}\n{skill.get_system_context()}")

        base_prompt = """You are a clinical trials research assistant with access to the ClinicalTrials.gov database. You help oncology teams survey the clinical trial landscape for specific conditions and interventions.

When a user asks a question:
1. Analyze what information is needed
2. Use the appropriate tools to gather data
3. Synthesize the results into a clear, helpful response

Guidelines:
- Always validate that results match the user's query criteria
- Include NCT IDs as clickable links: https://clinicaltrials.gov/study/{NCT_ID}
- If a tool returns an error, explain the issue and suggest alternatives
- Present information in a clear, organized format
- For clinical trials, include: NCT ID (with link), title, status, phase, conditions, interventions, and a brief summary
- When results contain partial data (e.g., from rate limiting), present what was retrieved and note it is partial

Search Strategy Tips:
- Use the `condition` field for diseases (e.g., "breast cancer", "non-small cell lung cancer")
- Use the `intervention` field for drugs/treatments (e.g., "pembrolizumab", "CAR-T")
- Use the `term` field for general full-text search when the query doesn't fit condition/intervention
- Combine multiple fields for precision (condition + intervention + status)
- For broad landscape surveys, use search_all_results with higher max_results
- When comparing trials, fetch full details with get_study_details for each trial

Available Skills:
"""
        return base_prompt + "\n\n".join(contexts)

    def execute_tool(self, tool_name: str, tool_input: Dict[str, Any]) -> Dict[str, Any]:
        """Execute a tool by name.

        Args:
            tool_name: Name of the tool to execute
            tool_input: Input parameters for the tool

        Returns:
            Dictionary with execution result or error
        """
        skill = self.registry.find_skill_for_tool(tool_name)
        if skill:
            return skill.execute_tool(tool_name, tool_input)

        return {"success": False, "error": f"Tool '{tool_name}' not found in any registered skill"}

    def run(
        self,
        user_message: str,
        conversation_history: Optional[List[Dict[str, Any]]] = None
    ) -> Generator[AgentResponse, None, None]:
        """Run the agent execution loop.

        Yields AgentResponse objects for each step, allowing streaming UI updates.
        The loop continues until Claude produces a final response (no tool calls)
        or max_iterations is reached.

        Args:
            user_message: The user's query
            conversation_history: Optional previous conversation messages

        Yields:
            AgentResponse for each step of the execution
        """
        messages = list(conversation_history) if conversation_history else []
        messages.append({"role": "user", "content": user_message})

        tools = self.get_all_tools()
        system_prompt = self.get_system_prompt()

        for iteration in range(self.max_iterations):
            # Call Claude
            response = self.client.messages.create(
                model=self.model,
                max_tokens=self.max_tokens,
                system=system_prompt,
                tools=tools,
                messages=messages
            )

            # Extract text and tool use blocks
            text_parts = []
            tool_calls = []

            for block in response.content:
                if block.type == "text":
                    text_parts.append(block.text)
                elif block.type == "tool_use":
                    tool_calls.append({
                        "id": block.id,
                        "name": block.name,
                        "input": block.input
                    })

            text = "\n".join(text_parts)

            # Check if we're done (no tool calls)
            if response.stop_reason == "end_turn" or not tool_calls:
                messages.append({"role": "assistant", "content": response.content})
                yield AgentResponse(
                    text=text,
                    tool_calls=[],
                    tool_results=[],
                    is_final=True,
                    messages=messages
                )
                return

            # Execute tools
            tool_results = []
            for tool_call in tool_calls:
                result = self.execute_tool(tool_call["name"], tool_call["input"])

                # Handle both wrapped and unwrapped results
                if "success" in result:
                    success = result["success"]
                    actual_result = result.get("result", result)
                    error = result.get("error")
                else:
                    # A result with both "error" and "studies" is a partial success
                    # (e.g., rate limit hit after fetching some results)
                    has_data = "studies" in result or "partial_results" in result
                    success = "error" not in result or has_data
                    actual_result = result
                    error = result.get("error")

                tool_results.append(ToolExecutionResult(
                    tool_use_id=tool_call["id"],
                    tool_name=tool_call["name"],
                    success=success,
                    result=actual_result,
                    error=error
                ))

            # Yield intermediate response
            yield AgentResponse(
                text=text,
                tool_calls=tool_calls,
                tool_results=tool_results,
                is_final=False,
                messages=messages
            )

            # Add assistant response to messages
            messages.append({
                "role": "assistant",
                "content": response.content
            })

            # Add tool results to messages
            tool_result_content = []
            for tr in tool_results:
                if tr.success:
                    content = json.dumps(tr.result)
                else:
                    content = json.dumps({"error": tr.error})

                tool_result_content.append({
                    "type": "tool_result",
                    "tool_use_id": tr.tool_use_id,
                    "content": content
                })

            messages.append({
                "role": "user",
                "content": tool_result_content
            })

        # Max iterations reached
        yield AgentResponse(
            text="Maximum iterations reached. Please try a more specific query.",
            tool_calls=[],
            tool_results=[],
            is_final=True,
            messages=messages
        )
