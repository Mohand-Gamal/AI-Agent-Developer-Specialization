# AI-Agent Tool Descriptions and Naming

Study notes for the Course 1 exercise implemented in `src/tool_descriptions_agent.py`, focusing on how to describe tools clearly so an AI agent can select, invoke, and validate them reliably.

## Why Structured Tool Metadata Matters

File operations and domain actions are obvious to developers, but ambiguous to an LLM without explicit context. Relying on bare Python functions alone leaves the model guessing tool names, argument names, types, and expectations.

By combining descriptive naming, clear docstrings, and structured JSON Schema metadata (`TOOL_SCHEMAS`), the agent receives an unambiguous contract for every available capability.

## Step 1: Python Functions with Docstrings

A Python function with a clear name and docstring establishes what the tool does in code:

```python
def list_python_files() -> List[str]:
    """Returns a list of all Python files in the src/ directory."""
    return sorted(f for f in os.listdir(SRC_DIR) if f.endswith(".py"))
```

While readable for humans, an LLM needs a standardized, machine-parseable specification of each tool's inputs and purpose.

## Step 2: Using JSON Schema to Define Parameters

JSON Schema describes each tool's name, purpose, parameter properties, types, and required fields:

```json
{
  "tool_name": "read_file",
  "description": "Reads the content of a specified file.",
  "parameters": {
    "type": "object",
    "properties": {
      "file_path": { "type": "string" }
    },
    "required": ["file_path"]
  }
}
```

And for writing generated documentation into `docs/`:

```json
{
  "tool_name": "write_doc_file",
  "description": "Writes a documentation file to the docs/ directory.",
  "parameters": {
    "type": "object",
    "properties": {
      "file_name": { "type": "string" },
      "content": { "type": "string" }
    },
    "required": ["file_name", "content"]
  }
}
```

### Why Parameters Are Modeled as an `"object"`

When the agent chooses an action, it outputs a structured JSON payload containing `tool_name` and an `args` dictionary:

```json
{
  "tool_name": "read_file",
  "args": {
    "file_path": "src/file.py"
  }
}
```

Because `args` is a JSON object mapping parameter names to values, `parameters` uses `"type": "object"` so it validates the entire `args` dictionary—even when the function takes multiple parameters (`file_name` and `content`) or none (`list_python_files`).

## Pre-Execution Validation & Self-Correction

In `src/tool_descriptions_agent.py`, `validate_tool_args` checks incoming `args` against `TOOL_SCHEMA_MAP` before any Python tool runs:

- Confirms `tool_name` is registered and `args` is a dictionary.
- Verifies all `required` fields are present and rejects unexpected extra keys.
- Checks primitive JSON Schema types (`string`, `integer`, `number`, `boolean`, `array`, `object`).

If validation fails, `execute_tool` returns `{"error": "..."}` into `memory` instead of crashing, allowing the agent to inspect the error message and correct its next tool invocation.
