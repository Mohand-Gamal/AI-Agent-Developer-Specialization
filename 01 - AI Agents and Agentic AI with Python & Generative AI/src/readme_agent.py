"""Course 1: Putting It All Together — Building a Simple README Agent."""

import argparse
import ast
import json
import os
from pathlib import Path
from typing import Callable, Dict, List, Optional, Tuple

from agent_framework import generate_response
from game.core import (
    Action,
    ActionRegistry,
    Agent,
    AgentFunctionCallingActionLanguage,
    Environment,
    Goal,
    Memory,
    Prompt,
)


def create_readme_goals() -> List[Goal]:
    """Define the Gather Information and Terminate goals for the README agent."""
    return [
        Goal(
            priority=1,
            name="Gather Information",
            description="Read each file in the project",
        ),
        Goal(
            priority=1,
            name="Terminate",
            description=(
                "Call the terminate call when you have read all the files "
                "and provide the content of the README in the terminate message"
            ),
        ),
    ]


def create_readme_registry(project_dir: str = ".") -> ActionRegistry:
    """Create and populate the ActionRegistry for inspecting Python project files."""

    def read_project_file(name: str) -> str:
        target_path = name if project_dir == "." else os.path.join(project_dir, name)
        with open(target_path, "r", encoding="utf-8") as f:
            return f.read()

    def list_project_files() -> List[str]:
        return sorted(
            [file for file in os.listdir(project_dir) if file.endswith(".py")]
        )

    action_registry = ActionRegistry()
    action_registry.register(
        Action(
            name="list_project_files",
            function=list_project_files,
            description="Lists all files in the project.",
            parameters={},
            terminal=False,
        )
    )
    action_registry.register(
        Action(
            name="read_project_file",
            function=read_project_file,
            description="Reads a file from the project.",
            parameters={
                "type": "object",
                "properties": {
                    "name": {"type": "string"},
                },
                "required": ["name"],
            },
            terminal=False,
        )
    )
    action_registry.register(
        Action(
            name="terminate",
            function=lambda message="": f"{message}\nTerminating...",
            description="Terminates the session and prints the message to the user.",
            parameters={
                "type": "object",
                "properties": {
                    "message": {"type": "string"},
                },
                "required": [],
            },
            terminal=True,
        )
    )
    return action_registry


def build_readme_agent(
    generate_response_fn: Callable[[Prompt], str] = generate_response,
    project_dir: str = ".",
) -> Agent:
    """Assemble the README Agent from GAME components."""
    return Agent(
        goals=create_readme_goals(),
        agent_language=AgentFunctionCallingActionLanguage(),
        action_registry=create_readme_registry(project_dir),
        generate_response=generate_response_fn,
        environment=Environment(),
    )


def _summarize_python_source(source: str) -> str:
    """Extract the first line of a Python module's docstring or fall back cleanly."""
    try:
        module = ast.parse(source)
        docstring = ast.get_docstring(module)
        if docstring:
            return docstring.strip().splitlines()[0]
    except SyntaxError:
        pass
    lines = len(source.splitlines())
    return f"Python module ({lines} lines)."


def _make_scripted_readme_responder() -> Callable[[Prompt], str]:
    """Build a deterministic responder following the First -> Middle -> Final flow."""
    state: Dict[str, object] = {
        "files": None,
        "index": 0,
        "summaries": [],
        "current_file": None,
    }

    def responder(prompt: Prompt) -> str:
        files = state["files"]
        if files is None:
            # First iteration: discover Python files in the project directory.
            state["files"] = []
            return json.dumps({"tool": "list_project_files", "args": {}})

        last_payload = json.loads(prompt.messages[-1]["content"])
        current_file = state["current_file"]

        if current_file is None:
            discovered = last_payload.get("result", [])
            files_list = list(discovered) if isinstance(discovered, list) else []
            state["files"] = files_list
            state["index"] = 0
        else:
            source = str(last_payload.get("result", ""))
            summaries: List[Tuple[str, str]] = state["summaries"]  # type: ignore[assignment]
            summaries.append((str(current_file), _summarize_python_source(source)))
            state["current_file"] = None

        files_list = state["files"]  # type: ignore[assignment]
        idx = int(state["index"])  # type: ignore[arg-type]

        if idx < len(files_list):
            # Middle iterations: read each Python file sequentially.
            next_file = files_list[idx]
            state["index"] = idx + 1
            state["current_file"] = next_file
            return json.dumps(
                {"tool": "read_project_file", "args": {"name": next_file}}
            )

        # Final iteration: synthesize a Markdown README and call terminate.
        summaries = state["summaries"]  # type: ignore[assignment]
        bullet_lines = [f"- `{name}` — {summary}" for name, summary in summaries]
        readme_text = (
            "# Project README\n\n"
            "## Python Modules\n\n"
            + ("\n".join(bullet_lines) if bullet_lines else "_No Python files found._")
        )
        return json.dumps({"tool": "terminate", "args": {"message": readme_text}})

    return responder


def run_demo(project_dir: Optional[str] = None) -> Memory:
    """Run the README Agent offline against the target directory (defaults to src/)."""
    target_dir = project_dir or str(Path(__file__).resolve().parent)
    agent = build_readme_agent(
        generate_response_fn=_make_scripted_readme_responder(),
        project_dir=target_dir,
    )
    final_memory = agent.run("Write a README for this project.", max_iterations=20)
    last_result = json.loads(final_memory.get_memories()[-1]["content"])
    print("\n=== Generated README Output ===")
    print(last_result.get("result", ""))
    print(f"Total memory items stored: {len(final_memory.get_memories())}")
    return final_memory


def main() -> None:
    """Run either the offline README Agent demo (--demo) or live LiteLLM mode."""
    parser = argparse.ArgumentParser(
        description="Putting It All Together: Building a Simple README Agent"
    )
    parser.add_argument(
        "--demo",
        action="store_true",
        help="Run the offline README Agent demonstration without calling a live LLM.",
    )
    parser.add_argument(
        "--dir",
        default=None,
        help="Project directory to inspect (defaults to src/ in --demo, '.' in live mode).",
    )
    parser.add_argument(
        "--prompt",
        default="Write a README for this project.",
        help="User prompt for live execution.",
    )
    args = parser.parse_args()

    if args.demo:
        run_demo(project_dir=args.dir)
        return

    agent = build_readme_agent(
        generate_response_fn=generate_response,
        project_dir=args.dir or ".",
    )
    final_memory = agent.run(args.prompt)
    print(final_memory.get_memories())


if __name__ == "__main__":
    main()
