"""Skill registry for managing and loading skills."""

from typing import Dict, List, Optional
from pathlib import Path
import importlib.util

from skills.base import BaseSkill


class SkillRegistry:
    """Registry for managing and loading skills.

    The registry maintains a collection of skills and provides methods
    for registering, unregistering, and querying skills.
    """

    def __init__(self):
        self._skills: Dict[str, BaseSkill] = {}

    def register(self, skill: BaseSkill) -> None:
        """Register a skill instance.

        Args:
            skill: The skill instance to register

        Raises:
            ValueError: If a skill with the same name is already registered
        """
        name = skill.metadata.name
        if name in self._skills:
            raise ValueError(f"Skill '{name}' is already registered")
        self._skills[name] = skill

    def unregister(self, name: str) -> None:
        """Unregister a skill by name.

        Args:
            name: The name of the skill to unregister
        """
        if name in self._skills:
            del self._skills[name]

    def get_skill(self, name: str) -> Optional[BaseSkill]:
        """Get a skill by name.

        Args:
            name: The skill name to look up

        Returns:
            BaseSkill if found, None otherwise
        """
        return self._skills.get(name)

    def get_all_skills(self) -> List[BaseSkill]:
        """Get all registered skills.

        Returns:
            List of all registered skill instances
        """
        return list(self._skills.values())

    def get_all_tool_names(self) -> List[str]:
        """Get names of all tools from all skills.

        Returns:
            List of tool names across all registered skills
        """
        tool_names = []
        for skill in self._skills.values():
            for tool in skill.tools:
                tool_names.append(tool.name)
        return tool_names

    def find_skill_for_tool(self, tool_name: str) -> Optional[BaseSkill]:
        """Find the skill that provides a given tool.

        Args:
            tool_name: The tool name to look up

        Returns:
            BaseSkill that provides the tool, or None if not found
        """
        for skill in self._skills.values():
            if skill.get_tool_by_name(tool_name):
                return skill
        return None

    @classmethod
    def create_with_defaults(cls) -> "SkillRegistry":
        """Create a registry with default skills loaded.

        Returns:
            SkillRegistry with all default skills registered
        """
        registry = cls()
        registry.load_default_skills()
        return registry

    def load_default_skills(self) -> None:
        """Load all default skills."""
        # Import and register the clinical trials skill
        from skills.clinical_trials.skill import ClinicalTrialsSkill
        self.register(ClinicalTrialsSkill())

    def load_skills_from_directory(self, skills_dir: Path) -> None:
        """Dynamically load skills from a directory.

        Each skill should be in its own subdirectory with a skill.py
        file containing a class that inherits from BaseSkill.

        Args:
            skills_dir: Path to the directory containing skill subdirectories
        """
        if not skills_dir.exists():
            return

        for skill_path in skills_dir.iterdir():
            if not skill_path.is_dir():
                continue

            skill_module_path = skill_path / "skill.py"
            if not skill_module_path.exists():
                continue

            try:
                # Dynamic import
                spec = importlib.util.spec_from_file_location(
                    f"skills.{skill_path.name}.skill",
                    skill_module_path
                )
                module = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(module)

                # Find BaseSkill subclass
                for attr_name in dir(module):
                    attr = getattr(module, attr_name)
                    if (isinstance(attr, type) and
                        issubclass(attr, BaseSkill) and
                        attr is not BaseSkill):
                        self.register(attr())
                        break

            except Exception as e:
                print(f"Warning: Failed to load skill from {skill_path}: {e}")
