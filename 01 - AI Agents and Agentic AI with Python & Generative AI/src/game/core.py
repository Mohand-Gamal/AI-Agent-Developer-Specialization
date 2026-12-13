"""Core GAME (Goals, Actions, Memory, Environment) framework components."""

from dataclasses import dataclass, field
import json
import time
import traceback
from typing import Any, Callable, Dict, List, Optional, Tuple


@dataclass(frozen=True)
class Goal:
    """Immutable definition of what an agent aims to accomplish and how."""

    priority: int
    name: str
    description: str


class Action:
    """Discrete agent capability backed by a Python callable and JSON Schema."""

    def __init__(
        self,
        name: str,
        function: Callable[..., Any],
        description: str,
        parameters: Dict[str, Any],
        terminal: bool = False,
    ) -> None:
        """Initialize an action with metadata, parameter schema, and callable."""
        self.name = name
        self.function = function
        self.description = description
        self.terminal = terminal
        self.parameters = parameters

    def execute(self, **args: Any) -> Any:
        """Execute the action's function with the provided keyword arguments."""
        return self.function(**args)


class ActionRegistry:
    """Registry for storing and looking up Action instances by name."""

    def __init__(self, actions: Optional[List[Action]] = None) -> None:
        """Initialize an action registry, optionally pre-populating it."""
        self.actions: Dict[str, Action] = {}
        if actions:
            for action in actions:
                self.register(action)

    def register(self, action: Action) -> None:
        """Register an action by its name."""
        self.actions[action.name] = action

    def get_action(self, name: str) -> Optional[Action]:
        """Retrieve a registered action by name, or None if not found."""
        return self.actions.get(name, None)

    def get_actions(self) -> List[Action]:
        """Get all registered actions."""
        return list(self.actions.values())


class Memory:
    """Working memory storing conversation and interaction messages."""

    def __init__(self) -> None:
        """Initialize an empty list of memory items."""
        self.items: List[Dict[str, Any]] = []

    def add_memory(self, memory: Dict[str, Any]) -> None:
        """Add memory to working memory."""
        self.items.append(memory)

    def get_memories(self, limit: Optional[int] = None) -> List[Dict[str, Any]]:
        """Get formatted conversation history for prompt."""
        return self.items[:limit]


class Environment:
    """Execution bridge between the agent and external tools."""

    def execute_action(self, action: Action, args: Dict[str, Any]) -> Dict[str, Any]:
        """Execute an action and return a structured result dictionary."""
        try:
            result = action.execute(**args)
            return self.format_result(result)
        except Exception as e:
            return {
                "tool_executed": False,
                "error": str(e),
                "traceback": traceback.format_exc(),
            }

    def format_result(self, result: Any) -> Dict[str, Any]:
        """Format a successful action result with execution metadata."""
        return {
            "tool_executed": True,
            "result": result,
            "timestamp": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        }


@dataclass
class Prompt:
    """Structured prompt payload passed to the LLM backend."""

    messages: List[Dict[str, Any]] = field(default_factory=list)
    tools: List[Dict[str, Any]] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)


class AgentLanguage:
    """Interface for formatting GAME state into prompts and parsing LLM responses."""

    def format_goals(self, goals: List[Goal]) -> List[Dict[str, str]]:
        """Sort goals by priority and format them into a single system message."""
        sorted_goals = sorted(goals, key=lambda g: g.priority)
        if not sorted_goals:
            return [{"role": "system", "content": "You are a helpful AI agent."}]

        goal_sections = [
            f"## Goal ({goal.name}, priority={goal.priority})\n{goal.description}"
            for goal in sorted_goals
        ]
        return [{"role": "system", "content": "\n\n".join(goal_sections)}]

    def format_memory(self, memory: Memory) -> List[Dict[str, Any]]:
        """Convert working memory items into standard role/content chat messages."""
        formatted: List[Dict[str, Any]] = []
        for item in memory.get_memories():
            role = item.get("role") or item.get("type", "user")
            formatted.append({"role": role, "content": item.get("content", "")})
        return formatted

    def construct_prompt(
        self,
        actions: List[Action],
        environment: Environment,
        goals: List[Goal],
        memory: Memory,
    ) -> Prompt:
        """Build a structured Prompt from goals, actions, memory, and environment."""
        raise NotImplementedError("Subclasses must implement this method")

    def parse_response(self, response: str) -> Dict[str, Any]:
        """Parse an LLM response string into an action invocation dictionary."""
        raise NotImplementedError("Subclasses must implement this method")


class AgentJsonActionLanguage(AgentLanguage):
    """AgentLanguage using natural language reasoning and fenced ```action JSON blocks."""

    action_format = """
<Stop and think step by step. Insert your thoughts here.>

```action
{
    "tool": "tool_name",
    "args": {...fill in arguments...}
}
```"""

    def format_actions(self, actions: List[Action]) -> List[Dict[str, str]]:
        """Format available actions as a system message with JSON usage instructions."""
        action_descriptions = [
            {
                "name": action.name,
                "description": action.description,
                "args": action.parameters,
            }
            for action in actions
        ]

        return [
            {
                "role": "system",
                "content": (
                    f"\nAvailable Tools: {json.dumps(action_descriptions, indent=4)}\n\n"
                    f"{self.action_format}\n"
                ),
            }
        ]

    def construct_prompt(
        self,
        actions: List[Action],
        environment: Environment,
        goals: List[Goal],
        memory: Memory,
    ) -> Prompt:
        """Build a Prompt embedding goals, tool descriptions, and conversation memory."""
        messages = (
            self.format_goals(goals)
            + self.format_actions(actions)
            + self.format_memory(memory)
        )
        return Prompt(
            messages=messages,
            tools=[],
            metadata={"environment": type(environment).__name__},
        )

    def parse_response(self, response: str) -> Dict[str, Any]:
        """Extract and parse the ```action JSON block from the LLM response."""
        try:
            start_marker = "```action"
            end_marker = "```"

            stripped_response = response.strip()
            start_index = stripped_response.find(start_marker)
            if start_index == -1:
                raise ValueError("Missing ```action block in response")

            content_start = start_index + len(start_marker)
            end_index = stripped_response.find(end_marker, content_start)
            if end_index == -1:
                raise ValueError("Missing closing ``` fence in response")

            json_str = stripped_response[content_start:end_index].strip()
            parsed = json.loads(json_str)
            if not isinstance(parsed, dict):
                raise ValueError("Action payload must be a JSON object")

            tool_name = parsed.get("tool") or parsed.get("tool_name")
            if not isinstance(tool_name, str) or not tool_name:
                raise ValueError("Action payload must specify a non-empty 'tool' name")

            args = parsed.get("args", {})
            if args is None:
                args = {}
            if not isinstance(args, dict):
                raise ValueError("Action 'args' must be a JSON object")

            return {"tool": tool_name, "args": args}
        except Exception as e:
            print(f"Failed to parse response: {str(e)}")
            raise


class AgentFunctionCallingActionLanguage(AgentLanguage):
    """AgentLanguage adapter targeting OpenAI/LiteLLM-style function calling."""

    def format_actions(self, actions: List[Action]) -> List[Dict[str, Any]]:
        """Convert Action objects into OpenAI/LiteLLM JSON Schema tool specs."""
        formatted_tools: List[Dict[str, Any]] = []
        for action in actions:
            schema = (
                action.parameters
                if action.parameters
                else {"type": "object", "properties": {}, "required": []}
            )
            formatted_tools.append(
                {
                    "type": "function",
                    "function": {
                        "name": action.name,
                        "description": action.description[:1024],
                        "parameters": schema,
                    },
                }
            )
        return formatted_tools

    def construct_prompt(
        self,
        actions: List[Action],
        environment: Environment,
        goals: List[Goal],
        memory: Memory,
    ) -> Prompt:
        """Build a Prompt combining priority-sorted goals, memory, and tool schemas."""
        messages = self.format_goals(goals) + self.format_memory(memory)
        tools = self.format_actions(actions)
        return Prompt(
            messages=messages,
            tools=tools,
            metadata={"environment": type(environment).__name__},
        )

    def parse_response(self, response: str) -> Dict[str, Any]:
        """Parse a JSON tool invocation ('tool' or 'tool_name') or fall back to terminate."""
        try:
            parsed = json.loads(response)
            if isinstance(parsed, dict):
                tool_name = parsed.get("tool") or parsed.get("tool_name")
                if isinstance(tool_name, str) and tool_name:
                    args = parsed.get("args", {})
                    return {
                        "tool": tool_name,
                        "args": args if isinstance(args, dict) else {},
                    }
        except (json.JSONDecodeError, TypeError):
            pass

        return {"tool": "terminate", "args": {"message": response}}


class Agent:
    """Reusable agent encapsulating GAME components and the core execution loop."""

    def __init__(
        self,
        goals: List[Goal],
        agent_language: AgentLanguage,
        action_registry: ActionRegistry,
        generate_response: Callable[[Prompt], str],
        environment: Environment,
    ) -> None:
        """Initialize an agent with its core GAME components."""
        self.goals = goals
        self.generate_response = generate_response
        self.agent_language = agent_language
        self.actions = action_registry
        self.environment = environment

    def construct_prompt(
        self, goals: List[Goal], memory: Memory, actions: ActionRegistry
    ) -> Prompt:
        """Build prompt with memory context."""
        return self.agent_language.construct_prompt(
            actions=actions.get_actions(),
            environment=self.environment,
            goals=goals,
            memory=memory,
        )

    def get_action(self, response: str) -> Tuple[Optional[Action], Dict[str, Any]]:
        """Parse the LLM response and look up the matching Action."""
        invocation = self.agent_language.parse_response(response)
        action = self.actions.get_action(invocation["tool"])
        return action, invocation

    def should_terminate(self, response: str) -> bool:
        """Return True if the selected action marks the end of the loop."""
        action_def, _ = self.get_action(response)
        return bool(action_def.terminal) if action_def is not None else False

    def set_current_task(self, memory: Memory, task: str) -> None:
        """Record the user's task in working memory."""
        memory.add_memory({"type": "user", "content": task})

    def update_memory(
        self, memory: Memory, response: str, result: Dict[str, Any]
    ) -> None:
        """Update memory with the agent's decision and the environment's response."""
        new_memories = [
            {"type": "assistant", "content": response},
            {"type": "user", "content": json.dumps(result)},
        ]
        for m in new_memories:
            memory.add_memory(m)

    def prompt_llm_for_action(self, full_prompt: Prompt) -> str:
        """Send the constructed prompt to the LLM backend and return its response."""
        response = self.generate_response(full_prompt)
        return response

    def run(
        self,
        user_input: str,
        memory: Optional[Memory] = None,
        max_iterations: int = 50,
    ) -> Memory:
        """Execute the GAME loop for this agent with a maximum iteration limit."""
        memory = memory or Memory()
        self.set_current_task(memory, user_input)

        for _ in range(max_iterations):
            # Construct a prompt that includes the Goals, Actions, and the current Memory
            prompt = self.construct_prompt(self.goals, memory, self.actions)

            print("Agent thinking...")
            # Generate a response from the agent
            response = self.prompt_llm_for_action(prompt)
            print(f"Agent Decision: {response}")

            # Determine which action the agent wants to execute
            action, invocation = self.get_action(response)

            # Execute the action in the environment
            result = self.environment.execute_action(action, invocation["args"])
            print(f"Action Result: {result}")

            # Update the agent's memory with information about what happened
            self.update_memory(memory, response, result)

            # Check if the agent has decided to terminate
            if self.should_terminate(response):
                break

        return memory
