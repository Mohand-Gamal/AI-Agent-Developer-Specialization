"""Course 1: Building a Simple AI Agent (Parts 1-3)."""

import json
import os
import re
from typing import Any, Dict, List

from dotenv import find_dotenv, load_dotenv
from litellm import completion

load_dotenv(find_dotenv())
MODEL = os.getenv("LLM_MODEL", "gemini/gemini-3.5-flash-lite")

# Step 1: Agent rules (system instructions) defining tools and output format.
agent_rules: List[Dict[str, str]] = [
    {
        "role": "system",
        "content": """
You are an AI agent that can perform tasks by using available tools.

Available tools:
- list_files() -> List[str]: List all files in the current directory.
- read_file(file_name: str) -> str: Read the content of a file.
- terminate(message: str): End the agent loop and print a summary to the user.

If a user asks about files, list them before reading.

Every response MUST have an action.
Respond in this format:

```action
{
    "tool_name": "insert tool_name",
    "args": {...fill in any required arguments here...}
}
```
""",
    }
]


# Step 2: Generate a response from the LLM using LiteLLM.
def generate_response(messages: List[Dict[str, str]]) -> str:
    """Send the constructed prompt messages to the LLM and return its text response."""
    response = completion(
        model=MODEL,
        messages=messages,
        max_tokens=1024,
    )
    return response.choices[0].message.content


# Step 3: Parse the response into a structured action dictionary.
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


# Step 4: Tool implementations for interacting with the environment.
def list_files() -> List[str]:
    """Return a sorted list of files in the current directory."""
    return sorted(f for f in os.listdir(".") if os.path.isfile(f))


def read_file(file_name: str) -> str:
    """Read and return the contents of ``file_name``."""
    try:
        with open(file_name, "r", encoding="utf-8") as file:
            return file.read()
    except FileNotFoundError:
        return f"Error: {file_name} not found."
    except (OSError, UnicodeDecodeError) as exc:
        return f"Error reading {file_name}: {exc}"


def run_agent(user_task: str, max_iterations: int = 10) -> List[Dict[str, str]]:
    """Run the iterative agent loop for a given user task and return memory."""
    iterations = 0
    memory: List[Dict[str, str]] = [{"role": "user", "content": user_task}]

    # The Agent Loop
    while iterations < max_iterations:
        # 1. Construct prompt: Combine agent rules with memory
        prompt = agent_rules + memory

        # 2. Generate response from LLM
        print("Agent thinking...")
        response = generate_response(prompt)
        print(f"Agent response: {response}")

        # 3. Parse response to determine action
        action = parse_action(response)

        # 4. Execute action
        result: Any = "Action executed"

        if action["tool_name"] == "list_files":
            result = {"result": list_files()}
        elif action["tool_name"] == "read_file":
            if "file_name" not in action["args"]:
                result = {"error": "Missing required argument: file_name"}
            else:
                result = {"result": read_file(action["args"]["file_name"])}
        elif action["tool_name"] == "error":
            result = {"error": action["args"].get("message", "Unknown error")}
        elif action["tool_name"] == "terminate":
            result = {"result": action["args"].get("message", "")}
        else:
            result = {"error": "Unknown action: " + str(action["tool_name"])}

        if action["tool_name"] != "terminate":
            print(f"Action result: {result}")

        # 5. Update memory with response and results
        memory.extend([
            {"role": "assistant", "content": response},
            {"role": "user", "content": json.dumps(result)},
        ])

        # 6. Check termination condition
        if action["tool_name"] == "terminate":
            print(action["args"].get("message", ""))
            break

        iterations += 1
    else:
        print(f"Reached maximum iterations ({max_iterations}) without terminating.")

    return memory


if __name__ == "__main__":
    user_task = input("What would you like the agent to do? ")
    run_agent(user_task)
