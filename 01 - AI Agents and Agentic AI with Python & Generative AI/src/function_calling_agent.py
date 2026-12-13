"""Course 1: Using LLM Function Calling for AI-Agent Interaction (Step 3)."""

import json
import os
from typing import Any, Callable, Dict, List, Tuple

from dotenv import find_dotenv, load_dotenv
from litellm import completion

load_dotenv(find_dotenv())
MODEL = os.getenv("LLM_MODEL", "gemini/gemini-3.5-flash-lite")


# 1. Define the Tool Functions
def list_files() -> List[str]:
    """List files in the current directory."""
    return sorted(os.listdir("."))


def read_file(file_name: str) -> str:
    """Read a file's contents."""
    try:
        with open(file_name, "r", encoding="utf-8") as file:
            return file.read()
    except FileNotFoundError:
        return f"Error: {file_name} not found."
    except IsADirectoryError:
        return f"Error: {file_name} is a directory, not a file."
    except (OSError, UnicodeDecodeError) as exc:
        return f"Error: {exc}"


# 2. Create a Function Registry
tool_functions: Dict[str, Callable[..., Any]] = {
    "list_files": list_files,
    "read_file": read_file,
}


# 3. Define Tool Specifications Using JSON Schema
tools: List[Dict[str, Any]] = [
    {
        "type": "function",
        "function": {
            "name": "list_files",
            "description": "Returns a list of files in the directory.",
            "parameters": {
                "type": "object",
                "properties": {},
                "required": [],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "read_file",
            "description": "Reads the content of a specified file in the directory.",
            "parameters": {
                "type": "object",
                "properties": {
                    "file_name": {"type": "string"},
                },
                "required": ["file_name"],
            },
        },
    },
]


# 4. Set Up the Agent's Instructions (no output-formatting rules required)
agent_rules: List[Dict[str, str]] = [
    {
        "role": "system",
        "content": """
You are an AI agent that can perform tasks by using available tools.

If a user asks about files, documents, or content, first list the files before reading them.
""",
    }
]


# 5. Make the API Call with Function Definitions
def generate_response(messages: List[Dict[str, Any]]) -> Any:
    """Send messages and tool specs to the LLM and return the assistant message."""
    response = completion(
        model=MODEL,
        messages=messages,
        tools=tools,
        max_tokens=1024,
    )
    return response.choices[0].message


# 6. Process and Execute Structured Tool Calls
def execute_tool_call(tool_call: Any) -> Tuple[str, Dict[str, Any], Any]:
    """Parse arguments from ``tool_call`` and execute the matching Python function."""
    tool_name = tool_call.function.name
    raw_arguments = tool_call.function.arguments or "{}"

    try:
        tool_args = json.loads(raw_arguments)
    except json.JSONDecodeError as exc:
        result: Any = {"error": f"Invalid JSON arguments for {tool_name}: {exc}"}
        print(f"Tool Name: {tool_name}")
        print(f"Tool Arguments: {raw_arguments}")
        print(f"Result: {result}")
        return tool_name, {}, result

    if not isinstance(tool_args, dict):
        result = {"error": f"Invalid JSON arguments for {tool_name}: expected object."}
        print(f"Tool Name: {tool_name}")
        print(f"Tool Arguments: {tool_args}")
        print(f"Result: {result}")
        return tool_name, {}, result

    tool_fn = tool_functions.get(tool_name)
    if tool_fn is None:
        result = {"error": f"Unknown tool: {tool_name}"}
    else:
        try:
            result = tool_fn(**tool_args)
        except TypeError as exc:
            result = {"error": f"Invalid arguments for {tool_name}: {exc}"}

    print(f"Tool Name: {tool_name}")
    print(f"Tool Arguments: {tool_args}")
    print(f"Result: {result}")
    return tool_name, tool_args, result


def _serialize_assistant_message(message: Any) -> Dict[str, Any]:
    """Serialize an LLM assistant message (preserving tool_calls and provider metadata)."""
    if hasattr(message, "model_dump"):
        return message.model_dump(exclude_none=True)

    serialized: Dict[str, Any] = {
        "role": "assistant",
        "content": getattr(message, "content", None),
    }
    tool_calls = getattr(message, "tool_calls", None)
    if tool_calls:
        serialized["tool_calls"] = [
            {
                "id": tc.id,
                "type": "function",
                "function": {
                    "name": tc.function.name,
                    "arguments": tc.function.arguments,
                },
            }
            for tc in tool_calls
        ]
    return serialized


def run_agent(user_task: str, max_iterations: int = 10) -> List[Dict[str, Any]]:
    """Run the multi-turn function-calling agent loop and return conversation memory."""
    memory: List[Dict[str, Any]] = [{"role": "user", "content": user_task}]

    for _ in range(max_iterations):
        messages = agent_rules + memory
        message = generate_response(messages)
        tool_calls = getattr(message, "tool_calls", None)

        if not tool_calls:
            text = getattr(message, "content", "") or ""
            print(text)
            memory.append({"role": "assistant", "content": text})
            break

        memory.append(_serialize_assistant_message(message))
        for tool_call in tool_calls:
            tool_name, _tool_args, result = execute_tool_call(tool_call)
            memory.append(
                {
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "name": tool_name,
                    "content": json.dumps(result),
                }
            )
    else:
        print(f"Reached maximum iterations ({max_iterations}) without a final response.")

    return memory


if __name__ == "__main__":
    user_task = input("What would you like me to do? ").strip()
    if user_task:
        run_agent(user_task)
