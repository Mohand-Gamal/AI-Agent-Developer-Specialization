"""Course 1: AI-Agent Tool Descriptions and Naming (Automating Documentation)."""

import json
import os
import re
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Tuple

from dotenv import find_dotenv, load_dotenv
from litellm import completion

load_dotenv(find_dotenv())
MODEL = os.getenv("LLM_MODEL", "gemini/gemini-3.5-flash-lite")

BASE_DIR = Path(__file__).resolve().parent.parent
SRC_DIR = BASE_DIR / "src"
DOCS_DIR = BASE_DIR / "docs"

# Step 1 & 2: Structured JSON Schema metadata describing available tools.
TOOL_SCHEMAS: List[Dict[str, Any]] = [
    {
        "tool_name": "list_python_files",
        "description": "Returns a list of all Python files in the src/ directory.",
        "parameters": {
            "type": "object",
            "properties": {},
            "required": [],
        },
    },
    {
        "tool_name": "read_file",
        "description": "Reads the content of a specified file.",
        "parameters": {
            "type": "object",
            "properties": {
                "file_path": {"type": "string"},
            },
            "required": ["file_path"],
        },
    },
    {
        "tool_name": "write_doc_file",
        "description": "Writes a documentation file to the docs/ directory.",
        "parameters": {
            "type": "object",
            "properties": {
                "file_name": {"type": "string"},
                "content": {"type": "string"},
            },
            "required": ["file_name", "content"],
        },
    },
    {
        "tool_name": "terminate",
        "description": "Ends the agent loop and prints a final summary to the user.",
        "parameters": {
            "type": "object",
            "properties": {
                "message": {"type": "string"},
            },
            "required": ["message"],
        },
    },
]

TOOL_SCHEMA_MAP: Dict[str, Dict[str, Any]] = {
    tool["tool_name"]: tool for tool in TOOL_SCHEMAS
}

_JSON_TYPE_VALIDATORS: Dict[str, Callable[[Any], bool]] = {
    "string": lambda v: isinstance(v, str),
    "integer": lambda v: isinstance(v, int) and not isinstance(v, bool),
    "number": lambda v: isinstance(v, (int, float)) and not isinstance(v, bool),
    "boolean": lambda v: isinstance(v, bool),
    "array": lambda v: isinstance(v, list),
    "object": lambda v: isinstance(v, dict),
}


def build_agent_rules(tool_schemas: List[Dict[str, Any]]) -> List[Dict[str, str]]:
    """Construct the system prompt embedding structured JSON Schema tool metadata."""
    formatted_schemas = json.dumps(tool_schemas, indent=2)
    return [
        {
            "role": "system",
            "content": f"""
You are an AI agent that automates documentation for Python code.
Your job is to scan Python files in the src/ directory, read their contents, and write clear Markdown documentation files in the docs/ directory.

Available tools (defined with JSON Schema):
{formatted_schemas}

Guidelines:
- Always list the Python files in src/ before reading them.
- Read each Python file before generating its documentation.
- Write each documentation file into docs/ using write_doc_file.
- Every response MUST invoke one tool in the exact format below.

Respond in this format:

```action
{{
  "tool_name": "read_file",
  "args": {{
    "file_path": "src/file.py"
  }}
}}
```
""",
        }
    ]


agent_rules: List[Dict[str, str]] = build_agent_rules(TOOL_SCHEMAS)


def generate_response(messages: List[Dict[str, str]]) -> str:
    """Send the constructed prompt messages to the LLM and return its text response."""
    response = completion(
        model=MODEL,
        messages=messages,
        max_tokens=2048,
    )
    return response.choices[0].message.content


def extract_markdown_block(response: str, block_type: str = "action") -> str:
    """Extract the contents of a fenced markdown block from ``response``.

    Looks first for a block labeled ``block_type`` (e.g. ```` ```action ````),
    then falls back to the first generic fenced block, and finally returns the
    stripped raw response if no fenced block is present.
    """
    typed_match = re.search(
        rf"```{re.escape(block_type)}\s*(.*?)```",
        response,
        re.DOTALL,
    )
    if typed_match:
        return typed_match.group(1).strip()

    generic_match = re.search(r"```\s*(.*?)```", response, re.DOTALL)
    if generic_match:
        return generic_match.group(1).strip()

    return response.strip()


def parse_action(response: str) -> Dict[str, Any]:
    """Parse the LLM response into a structured action dictionary."""
    try:
        extracted = extract_markdown_block(response, "action")
        response_json = json.loads(extracted)
        if (
            isinstance(response_json, dict)
            and "tool_name" in response_json
            and "args" in response_json
            and isinstance(response_json["args"], dict)
        ):
            return response_json
        return {
            "tool_name": "error",
            "args": {"message": "You must respond with a JSON tool invocation."},
        }
    except json.JSONDecodeError:
        return {
            "tool_name": "error",
            "args": {
                "message": "Invalid JSON response. You must respond with a JSON tool invocation."
            },
        }


def validate_tool_args(tool_name: str, args: Any) -> Tuple[bool, Optional[str]]:
    """Validate ``args`` against the JSON Schema defined for ``tool_name``."""
    schema = TOOL_SCHEMA_MAP.get(tool_name)
    if schema is None:
        return False, f"Unknown tool: {tool_name}"

    if not isinstance(args, dict):
        return False, f"Invalid args for {tool_name}: expected an object."

    parameters = schema.get("parameters", {})
    properties = parameters.get("properties", {})
    required = parameters.get("required", [])

    missing = [key for key in required if key not in args]
    if missing:
        return False, (
            f"Missing required argument(s) for {tool_name}: {', '.join(missing)}"
        )

    unexpected = [key for key in args if key not in properties]
    if unexpected:
        return False, (
            f"Unexpected argument(s) for {tool_name}: {', '.join(unexpected)}"
        )

    for key, value in args.items():
        expected_type = properties[key].get("type")
        validator = _JSON_TYPE_VALIDATORS.get(expected_type)
        if validator is not None and not validator(value):
            return False, (
                f"Invalid type for argument '{key}' in {tool_name}: "
                f"expected {expected_type}."
            )

    return True, None


# Tool implementations
def list_python_files() -> List[str]:
    """Returns a list of all Python files in the src/ directory."""
    if not SRC_DIR.exists():
        return []
    return sorted(f for f in os.listdir(SRC_DIR) if f.endswith(".py"))


def read_file(file_path: str) -> str:
    """Reads the content of a specified file within the course directory."""
    base_resolved = BASE_DIR.resolve()
    requested = Path(file_path)

    if requested.is_absolute():
        candidate = requested.resolve()
    else:
        candidate = (base_resolved / requested).resolve()
        # Allow bare Python filenames returned by list_python_files() to resolve in src/.
        if (
            not candidate.exists()
            and requested.parent == Path(".")
            and "/" not in file_path
            and "\\" not in file_path
        ):
            candidate = (SRC_DIR / requested).resolve()

    if not candidate.is_relative_to(base_resolved):
        return "Error: Access denied outside course directory."

    try:
        with open(candidate, "r", encoding="utf-8") as file:
            return file.read()
    except FileNotFoundError:
        return f"Error: {file_path} not found."
    except IsADirectoryError:
        return f"Error: {file_path} is a directory, not a file."
    except (OSError, UnicodeDecodeError) as exc:
        return f"Error reading {file_path}: {exc}"


def write_doc_file(file_name: str, content: str) -> str:
    """Writes a documentation file to the docs/ directory."""
    normalized = file_name.strip()
    for prefix in ("docs/", "docs\\"):
        if normalized.startswith(prefix):
            normalized = normalized[len(prefix):]
            break

    if not normalized:
        return "Error: file_name must not be empty."

    docs_resolved = DOCS_DIR.resolve()
    target = (docs_resolved / normalized).resolve()

    if not target.is_relative_to(docs_resolved) or target == docs_resolved:
        return "Error: Access denied outside docs/ directory."

    try:
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")
        rel_path = target.relative_to(docs_resolved).as_posix()
        return f"Successfully wrote documentation to docs/{rel_path}"
    except OSError as exc:
        return f"Error writing {file_name}: {exc}"


TOOL_FUNCTIONS: Dict[str, Callable[..., Any]] = {
    "list_python_files": list_python_files,
    "read_file": read_file,
    "write_doc_file": write_doc_file,
}


def execute_tool(tool_name: str, args: Dict[str, Any]) -> Dict[str, Any]:
    """Validate arguments and execute the requested tool."""
    if tool_name == "error":
        return {"error": args.get("message", "Unknown error")}

    is_valid, error_msg = validate_tool_args(tool_name, args)
    if not is_valid:
        return {"error": error_msg}

    if tool_name == "terminate":
        return {"result": args["message"]}

    tool_fn = TOOL_FUNCTIONS[tool_name]
    return {"result": tool_fn(**args)}


def run_agent(user_task: str, max_iterations: int = 15) -> List[Dict[str, str]]:
    """Run the iterative documentation agent loop and return conversation memory."""
    iterations = 0
    memory: List[Dict[str, str]] = [{"role": "user", "content": user_task}]

    while iterations < max_iterations:
        # 1. Construct prompt: Combine agent rules with memory
        prompt = agent_rules + memory

        # 2. Generate response from LLM
        print("Agent thinking...")
        response = generate_response(prompt)
        print(f"Agent response: {response}")

        # 3. Parse response to determine action
        action = parse_action(response)
        tool_name = action["tool_name"]
        args = action["args"]

        # 4. Validate and execute action
        result = execute_tool(tool_name, args)

        if tool_name != "terminate":
            print(f"Action result: {result}")

        # 5. Update memory with response and results
        memory.extend(
            [
                {"role": "assistant", "content": response},
                {"role": "user", "content": json.dumps(result)},
            ]
        )

        # 6. Check termination condition
        if tool_name == "terminate" and "result" in result:
            print(result["result"])
            break

        iterations += 1
    else:
        print(f"Reached maximum iterations ({max_iterations}) without terminating.")

    return memory


if __name__ == "__main__":
    default_task = (
        "Generate markdown documentation files in docs/ for all Python files in src/."
    )
    user_task = (
        input("What would you like the agent to do? [Press Enter for default]: ").strip()
        or default_task
    )
    run_agent(user_task)
