"""Course 1: Tool Decorators — Keeping Code and Documentation in Sync."""

import argparse
import json
import os
from typing import Any, Callable, Dict, List

from agent_framework import generate_response
from game.core import (
    Agent,
    AgentFunctionCallingActionLanguage,
    Environment,
    Goal,
    Memory,
    Prompt,
)
from game.tools import PythonActionRegistry, register_tool, tools, tools_by_tag


@register_tool(tags=["file_operations", "read"])
def list_project_files(extension: str = ".py") -> List[str]:
    """List sorted files in the current directory, optionally filtered by extension.

    Args:
        extension: File suffix to filter by (pass "" to list all files)

    Returns:
        Sorted list of matching file names in the current directory
    """
    entries = sorted(os.listdir("."))
    if not extension:
        return entries
    return [entry for entry in entries if entry.endswith(extension)]


@register_tool(tags=["file_operations", "read"])
def read_file(file_path: str, encoding: str = "utf-8") -> str:
    """Reads and returns the content of a file.

    Args:
        file_path: The path to the file to read
        encoding: The character encoding to use (default: utf-8)

    Returns:
        The contents of the file as a string
    """
    with open(file_path, "r", encoding=encoding) as f:
        return f.read()


@register_tool(tags=["file_operations", "search"])
def search_in_file(
    file_path: str, search_term: str, max_results: int = 10
) -> List[Dict[str, Any]]:
    """Search for a term in a file and return matching line numbers and text.

    Args:
        file_path: Path to the file to search
        search_term: Substring to match on each line
        max_results: Maximum number of matches to return

    Returns:
        List of dictionaries containing line number and matched text
    """
    matches: List[Dict[str, Any]] = []
    with open(file_path, "r", encoding="utf-8") as f:
        for line_number, line in enumerate(f, start=1):
            if search_term in line:
                matches.append({"line": line_number, "text": line.strip()})
                if len(matches) >= max_results:
                    break
    return matches


@register_tool(tags=["system"], terminal=True)
def terminate(message: str = "") -> str:
    """Terminates the agent loop and returns a final summary message."""
    return message


def build_decorated_file_agent(
    generate_response_fn: Callable[[Prompt], str] = generate_response,
) -> Agent:
    """Build a file-operations Agent populated from @register_tool metadata."""
    goals = [
        Goal(
            priority=1,
            name="File Inspection",
            description=(
                "List, search, and read files using the registered file_operations tools, "
                "then call terminate with a clear summary."
            ),
        )
    ]
    registry = PythonActionRegistry(tags=["file_operations", "system"])
    return Agent(
        goals=goals,
        agent_language=AgentFunctionCallingActionLanguage(),
        action_registry=registry,
        generate_response=generate_response_fn,
        environment=Environment(),
    )


def _make_scripted_decorator_responder() -> Callable[[Prompt], str]:
    """Build a deterministic 4-step responder exercising all decorated tools."""
    step = {"index": 0}

    def responder(prompt: Prompt) -> str:
        idx = step["index"]
        step["index"] += 1

        if idx == 0:
            return json.dumps(
                {"tool": "list_project_files", "args": {"extension": ".md"}}
            )
        if idx == 1:
            last_result = json.loads(prompt.messages[-1]["content"])
            files = last_result.get("result", [])
            target = "README.md" if "README.md" in files else __file__
            return json.dumps(
                {
                    "tool": "search_in_file",
                    "args": {
                        "file_path": target,
                        "search_term": "Agent",
                        "max_results": 3,
                    },
                }
            )
        if idx == 2:
            return json.dumps(
                {
                    "tool": "read_file",
                    "args": {
                        "file_path": "README.md"
                        if os.path.isfile("README.md")
                        else __file__,
                        "encoding": "utf-8",
                    },
                }
            )

        last_result = json.loads(prompt.messages[-1]["content"])
        content = str(last_result.get("result", ""))
        return json.dumps(
            {
                "tool": "terminate",
                "args": {
                    "message": (
                        f"Inspected decorated tools and read {len(content.splitlines())} lines."
                    )
                },
            }
        )

    return responder


def run_demo() -> Memory:
    """Inspect auto-extracted schemas and run the decorated-tools Agent offline."""
    print("=== Auto-Extracted Tool Schemas ===")
    for name, spec in tools.items():
        print(
            f"- {name} (terminal={spec['terminal']}, tags={spec['tags']}): "
            f"{json.dumps(spec['parameters'])}"
        )

    print("\n=== Tag Index (tools_by_tag) ===")
    print(json.dumps(tools_by_tag, indent=2))

    agent = build_decorated_file_agent(_make_scripted_decorator_responder())
    print("\n=== PythonActionRegistry Loaded Actions ===")
    print([action.name for action in agent.actions.get_actions()])

    print("\n=== Running Agent Loop ===")
    memory = agent.run(
        "Find markdown files, search for Agent references, and summarize.",
        max_iterations=10,
    )
    print(f"Memory items stored: {len(memory.get_memories())}")
    return memory


def main() -> None:
    """Run either the offline demo (--demo) or the interactive LiteLLM agent."""
    parser = argparse.ArgumentParser(
        description="Tool Decorators: Keeping Code and Documentation in Sync"
    )
    parser.add_argument(
        "--demo",
        action="store_true",
        help="Run the offline decorator inspection and Agent loop demo.",
    )
    args = parser.parse_args()

    if args.demo:
        run_demo()
        return

    user_input = input("What would you like me to do? ").strip()
    if not user_input:
        return

    agent = build_decorated_file_agent(generate_response)
    final_memory = agent.run(user_input, max_iterations=10)
    for item in final_memory.get_memories():
        print(f"\n{item['type'].upper()}: {item['content']}")


if __name__ == "__main__":
    main()
