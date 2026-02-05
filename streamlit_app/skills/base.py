"""Base classes for the skills framework."""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any, Callable, Dict, List, Optional


@dataclass
class ToolDefinition:
    """Represents a tool that can be used by Claude.

    Attributes:
        name: Unique identifier for the tool
        description: Human-readable description of what the tool does
        input_schema: JSON Schema defining the tool's parameters
        executor: Function that executes the tool
    """
    name: str
    description: str
    input_schema: Dict[str, Any]
    executor: Callable[..., Any]

    def to_anthropic_format(self) -> Dict[str, Any]:
        """Convert to Anthropic API tool format."""
        return {
            "name": self.name,
            "description": self.description,
            "input_schema": self.input_schema
        }


@dataclass
class SkillMetadata:
    """Metadata for a skill.

    Attributes:
        name: Unique identifier for the skill
        version: Semantic version string
        description: Human-readable description
        author: Skill author/maintainer
        rate_limit: Optional requests per minute limit
    """
    name: str
    version: str
    description: str
    author: str = "Unknown"
    rate_limit: Optional[int] = None


class BaseSkill(ABC):
    """Abstract base class for all skills.

    To create a new skill:
    1. Subclass BaseSkill
    2. Implement metadata, tools, and get_system_context
    3. Register with SkillRegistry
    """

    @property
    @abstractmethod
    def metadata(self) -> SkillMetadata:
        """Return skill metadata."""
        pass

    @property
    @abstractmethod
    def tools(self) -> List[ToolDefinition]:
        """Return list of tools provided by this skill."""
        pass

    @abstractmethod
    def get_system_context(self) -> str:
        """Return system context/instructions for Claude about this skill.

        This context is included in the system prompt to help Claude
        understand how to use the skill's tools effectively.
        """
        pass

    def get_tool_by_name(self, name: str) -> Optional[ToolDefinition]:
        """Get a tool definition by name.

        Args:
            name: The tool name to look up

        Returns:
            ToolDefinition if found, None otherwise
        """
        for tool in self.tools:
            if tool.name == name:
                return tool
        return None

    def execute_tool(self, tool_name: str, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Execute a tool by name with given inputs.

        Args:
            tool_name: Name of the tool to execute
            inputs: Dictionary of input parameters

        Returns:
            Dictionary with 'success' and 'result' or 'error' keys
        """
        tool = self.get_tool_by_name(tool_name)
        if not tool:
            return {
                "success": False,
                "error": f"Tool '{tool_name}' not found in skill '{self.metadata.name}'"
            }

        try:
            result = tool.executor(**inputs)
            return {"success": True, "result": result}
        except Exception as e:
            return {"success": False, "error": str(e)}
