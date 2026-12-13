"""Course 1: Building a Simple Agent Framework (Parts 1-4 Merged)."""

import argparse
import json
import os
from typing import Callable, List, Optional, Tuple

from game.core import (
    Action,
    ActionRegistry,
    Agent,
    AgentFunctionCallingActionLanguage,
    AgentJsonActionLanguage,
    AgentLanguage,
    Environment,
    Goal,
    Memory,
    Prompt,
)

# ---------------------------------------------------------------------------
# LLM Backend (lazy-imported so offline demos and tests stay fast)
# ---------------------------------------------------------------------------


def generate_response(prompt: Prompt) -> str:
    """Send structured Prompt messages and tools to LiteLLM and return JSON."""
    from dotenv import find_dotenv, load_dotenv
    from litellm import completion

    load_dotenv(find_dotenv())
    model = os.getenv("LLM_MODEL", "gemini/gemini-3.5-flash-lite")

    response = completion(
        model=model,
        messages=prompt.messages,
        tools=prompt.tools or None,
        max_tokens=1024,
    )
    message = response.choices[0].message
    tool_calls = getattr(message, "tool_calls", None)
    if tool_calls:
        first_call = tool_calls[0]
        raw_args = first_call.function.arguments or "{}"
        try:
            parsed_args = json.loads(raw_args)
        except json.JSONDecodeError:
            parsed_args = {}
        return json.dumps(
            {
                "tool": first_call.function.name,
                "args": parsed_args if isinstance(parsed_args, dict) else {},
            }
        )

    text = getattr(message, "content", "") or "Task complete."
    return text


# ---------------------------------------------------------------------------
# Shared Tool Functions
# ---------------------------------------------------------------------------


def list_files() -> List[str]:
    """List files in the current directory."""
    return os.listdir(".")


def read_file(file_name: str) -> str:
    """Read a file's contents."""
    try:
        with open(file_name, "r", encoding="utf-8") as file:
            return file.read()
    except FileNotFoundError:
        return f"Error: {file_name} not found."
    except Exception as e:
        return f"Error: {str(e)}"


def search_in_file(file_name: str, search_term: str) -> List[Tuple[int, str]]:
    """Search for a term in a file and return matching (line_number, line) tuples."""
    results: List[Tuple[int, str]] = []
    with open(file_name, "r", encoding="utf-8") as f:
        for i, line in enumerate(f.readlines()):
            if search_term in line:
                results.append((i + 1, line.strip()))
    return results


def terminate(message: str) -> str:
    """Terminate the agent loop and provide a summary message."""
    return message


def add_numbers(a: float, b: float) -> float:
    """Return the sum of two numbers."""
    return a + b


def multiply_numbers(a: float, b: float) -> float:
    """Return the product of two numbers."""
    return a * b


# ---------------------------------------------------------------------------
# Part 1: File Management Goal & Registry
# ---------------------------------------------------------------------------

file_management_goal = Goal(
    priority=1,
    name="file_management",
    description="""Manage files in the current directory by:
    1. Listing files when needed
    2. Reading file contents when needed
    3. Searching within files when information is required
    4. Providing helpful explanations about file contents""",
)


def create_file_management_registry() -> ActionRegistry:
    """Create and populate the Part 1 action registry for file management."""
    action_registry = ActionRegistry()

    action_registry.register(
        Action(
            name="list_files",
            function=list_files,
            description="List all files in the current directory",
            parameters={
                "type": "object",
                "properties": {},
                "required": [],
            },
            terminal=False,
        )
    )

    action_registry.register(
        Action(
            name="read_file",
            function=read_file,
            description="Read the contents of a specific file",
            parameters={
                "type": "object",
                "properties": {
                    "file_name": {
                        "type": "string",
                        "description": "Name of the file to read",
                    }
                },
                "required": ["file_name"],
            },
            terminal=False,
        )
    )

    action_registry.register(
        Action(
            name="search_in_file",
            function=search_in_file,
            description="Search for a term in a specific file",
            parameters={
                "type": "object",
                "properties": {
                    "file_name": {
                        "type": "string",
                        "description": "Name of the file to search in",
                    },
                    "search_term": {
                        "type": "string",
                        "description": "Term to search for",
                    },
                },
                "required": ["file_name", "search_term"],
            },
            terminal=False,
        )
    )

    return action_registry


# ---------------------------------------------------------------------------
# Part 2: Specialized Agent Builder (Swapping GAME Components)
# ---------------------------------------------------------------------------


def build_calculator_agent(generate_response_fn: Callable[[Prompt], str]) -> Agent:
    """Create a specialized arithmetic Agent sharing the exact same Agent loop."""
    math_goal = Goal(
        priority=1,
        name="arithmetic_solver",
        description=(
            "Solve multi-step arithmetic requests using add and multiply tools, "
            "then call terminate with the final answer."
        ),
    )
    registry = ActionRegistry(
        [
            Action(
                name="add",
                function=add_numbers,
                description="Add two numbers together",
                parameters={
                    "type": "object",
                    "properties": {
                        "a": {"type": "number", "description": "First number"},
                        "b": {"type": "number", "description": "Second number"},
                    },
                    "required": ["a", "b"],
                },
                terminal=False,
            ),
            Action(
                name="multiply",
                function=multiply_numbers,
                description="Multiply two numbers together",
                parameters={
                    "type": "object",
                    "properties": {
                        "a": {"type": "number", "description": "First number"},
                        "b": {"type": "number", "description": "Second number"},
                    },
                    "required": ["a", "b"],
                },
                terminal=False,
            ),
            Action(
                name="terminate",
                function=terminate,
                description="Terminates the conversation. Prints the provided message for the user.",
                parameters={
                    "type": "object",
                    "properties": {"message": {"type": "string"}},
                    "required": ["message"],
                },
                terminal=True,
            ),
        ]
    )
    return Agent(
        goals=[math_goal],
        agent_language=AgentFunctionCallingActionLanguage(),
        action_registry=registry,
        generate_response=generate_response_fn,
        environment=Environment(),
    )


# ---------------------------------------------------------------------------
# Part 3: File Explorer Agent Built on the GAME Framework
# ---------------------------------------------------------------------------


def create_file_explorer_goals() -> List[Goal]:
    """Define clear goals for the File Explorer Agent."""
    return [
        Goal(
            priority=1,
            name="Explore Files",
            description="Explore files in the current directory by listing and reading them",
        ),
        Goal(
            priority=2,
            name="Terminate",
            description="Terminate the session when tasks are complete with a helpful summary",
        ),
    ]


def create_file_explorer_registry() -> ActionRegistry:
    """Create and register the File Explorer Agent actions."""
    action_registry = ActionRegistry()

    action_registry.register(
        Action(
            name="list_files",
            function=list_files,
            description="Returns a list of files in the directory.",
            parameters={},
            terminal=False,
        )
    )

    action_registry.register(
        Action(
            name="read_file",
            function=read_file,
            description="Reads the content of a specified file in the directory.",
            parameters={
                "type": "object",
                "properties": {
                    "file_name": {"type": "string"},
                },
                "required": ["file_name"],
            },
            terminal=False,
        )
    )

    action_registry.register(
        Action(
            name="terminate",
            function=terminate,
            description="Terminates the conversation. Prints the provided message for the user.",
            parameters={
                "type": "object",
                "properties": {
                    "message": {"type": "string"},
                },
                "required": ["message"],
            },
            terminal=True,
        )
    )

    return action_registry


def build_file_explorer_agent(
    generate_response_fn: Callable[[Prompt], str] = generate_response,
    agent_language: Optional[AgentLanguage] = None,
) -> Agent:
    """Build the File Explorer Agent with a swappable AgentLanguage."""
    return Agent(
        goals=create_file_explorer_goals(),
        agent_language=agent_language or AgentFunctionCallingActionLanguage(),
        action_registry=create_file_explorer_registry(),
        generate_response=generate_response_fn,
        environment=Environment(),
    )


# ---------------------------------------------------------------------------
# Offline Demonstration (Covers Parts 1-3 Without Calling a Live LLM)
# ---------------------------------------------------------------------------


def _make_scripted_math_responder() -> Callable[[Prompt], str]:
    """Build a deterministic 3-step responder for the calculator agent."""
    step = {"index": 0}

    def responder(prompt: Prompt) -> str:
        idx = step["index"]
        step["index"] += 1

        if idx == 0:
            return json.dumps({"tool": "add", "args": {"a": 6, "b": 4}})
        if idx == 1:
            last_result = json.loads(prompt.messages[-1]["content"])
            sum_value = last_result.get("result", 0)
            return json.dumps({"tool": "multiply", "args": {"a": sum_value, "b": 3}})

        last_result = json.loads(prompt.messages[-1]["content"])
        final_value = last_result.get("result", 0)
        return json.dumps(
            {
                "tool": "terminate",
                "args": {"message": f"(6 + 4) * 3 = {final_value}"},
            }
        )

    return responder


def _make_scripted_explorer_responder() -> Callable[[Prompt], str]:
    """Build a deterministic 3-step responder for the file explorer agent."""
    step = {"index": 0}

    def responder(prompt: Prompt) -> str:
        idx = step["index"]
        step["index"] += 1

        if idx == 0:
            return json.dumps({"tool": "list_files", "args": {}})
        if idx == 1:
            last_result = json.loads(prompt.messages[-1]["content"])
            entries = last_result.get("result", [])
            target = "README.md" if "README.md" in entries and os.path.isfile("README.md") else __file__
            return json.dumps({"tool": "read_file", "args": {"file_name": target}})

        last_result = json.loads(prompt.messages[-1]["content"])
        content = str(last_result.get("result", ""))
        line_count = len(content.splitlines())
        return json.dumps(
            {
                "tool": "terminate",
                "args": {
                    "message": f"Explored directory ({line_count} lines read from target file)."
                },
            }
        )

    return responder


def _make_scripted_json_explorer_responder() -> Callable[[Prompt], str]:
    """Build a deterministic 3-step responder emitting prose + ```action blocks."""
    step = {"index": 0}

    def responder(prompt: Prompt) -> str:
        idx = step["index"]
        step["index"] += 1

        if idx == 0:
            return (
                "First, let me list the files in the current directory.\n\n"
                "```action\n"
                + json.dumps({"tool": "list_files", "args": {}}, indent=4)
                + "\n```"
            )
        if idx == 1:
            last_result = json.loads(prompt.messages[-1]["content"])
            entries = last_result.get("result", [])
            target = (
                "README.md"
                if "README.md" in entries and os.path.isfile("README.md")
                else __file__
            )
            return (
                f"Now let me read {target} to inspect its contents.\n\n"
                "```action\n"
                + json.dumps(
                    {"tool": "read_file", "args": {"file_name": target}}, indent=4
                )
                + "\n```"
            )

        last_result = json.loads(prompt.messages[-1]["content"])
        content = str(last_result.get("result", ""))
        line_count = len(content.splitlines())
        return (
            "I have enough information to summarize the directory.\n\n"
            "```action\n"
            + json.dumps(
                {
                    "tool": "terminate",
                    "args": {
                        "message": (
                            f"Explored directory via JSON action blocks ({line_count} lines read)."
                        )
                    },
                },
                indent=4,
            )
            + "\n```"
        )

    return responder


def run_demo() -> None:
    """Exercise Parts 1, 2, 3, and 4 offline in a single walkthrough."""
    print("=== Part 1: Core GAME Components ===")
    print(f"Goal(priority={file_management_goal.priority}, name={file_management_goal.name!r})")
    fm_registry = create_file_management_registry()
    print("Registered actions:", [a.name for a in fm_registry.get_actions()])

    env = Environment()
    list_res = env.execute_action(fm_registry.get_action("list_files"), {})
    target_file = "README.md" if "README.md" in list_res["result"] and os.path.isfile("README.md") else __file__
    search_res = env.execute_action(
        fm_registry.get_action("search_in_file"),
        {"file_name": target_file, "search_term": "Agent"},
    )
    err_res = env.execute_action(
        fm_registry.get_action("search_in_file"),
        {"file_name": "__nonexistent_game_file__.txt", "search_term": "Agent"},
    )
    print(
        f"Environment search_in_file -> ok={search_res['tool_executed']} "
        f"(matches={len(search_res['result'])}), missing_file_ok={err_res['tool_executed']}"
    )

    demo_memory = Memory()
    demo_memory.add_memory({"type": "user", "content": f"Search {target_file}"})
    demo_memory.add_memory({"type": "assistant", "content": f"Found {len(search_res['result'])} match(es)."})
    print(f"Memory items stored: {len(demo_memory.get_memories())}")

    print("\n=== Part 2: Reusable Agent Loop (Calculator Specialization) ===")
    calc_agent = build_calculator_agent(_make_scripted_math_responder())
    calc_memory = calc_agent.run("Compute (6 + 4) * 3.", max_iterations=10)
    print(f"Calculator memory items: {len(calc_memory.get_memories())}")

    print("\n=== Part 3: File Explorer Agent with AgentFunctionCallingActionLanguage ===")
    file_explorer_agent = build_file_explorer_agent(_make_scripted_explorer_responder())
    final_memory = file_explorer_agent.run(
        "List files in the current directory and summarize one.",
        max_iterations=10,
    )
    for item in final_memory.get_memories():
        content = str(item["content"])
        preview = content if len(content) <= 220 else content[:220] + "..."
        print(f"\n{item['type'].upper()}: {preview}")

    print("\n=== Part 4: Swappable AgentLanguage (AgentJsonActionLanguage) ===")
    json_explorer_agent = build_file_explorer_agent(
        generate_response_fn=_make_scripted_json_explorer_responder(),
        agent_language=AgentJsonActionLanguage(),
    )
    json_memory = json_explorer_agent.run(
        "List files in the current directory and summarize one using ```action blocks.",
        max_iterations=10,
    )
    print(f"JSON-language agent memory items: {len(json_memory.get_memories())}")


def main() -> None:
    """Run either the offline Parts 1-4 demo (--demo) or the interactive File Explorer Agent."""
    parser = argparse.ArgumentParser(
        description="Building a Simple Agent Framework (Parts 1-4 Merged)"
    )
    parser.add_argument(
        "--demo",
        action="store_true",
        help="Run the offline Parts 1-4 demonstration without calling a live LLM.",
    )
    parser.add_argument(
        "--language",
        choices=["function_calling", "json"],
        default="function_calling",
        help="Select AgentLanguage for interactive mode (default: function_calling).",
    )
    args = parser.parse_args()

    if args.demo:
        run_demo()
        return

    selected_language: AgentLanguage = (
        AgentJsonActionLanguage()
        if args.language == "json"
        else AgentFunctionCallingActionLanguage()
    )
    file_explorer_agent = build_file_explorer_agent(
        generate_response_fn=generate_response,
        agent_language=selected_language,
    )
    user_input = input("What would you like me to do? ").strip()
    if not user_input:
        return

    final_memory = file_explorer_agent.run(user_input, max_iterations=10)
    for item in final_memory.get_memories():
        print(f"\n{item['type'].upper()}: {item['content']}")


if __name__ == "__main__":
    main()
