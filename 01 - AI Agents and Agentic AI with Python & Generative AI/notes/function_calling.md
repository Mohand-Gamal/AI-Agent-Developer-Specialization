# Using LLM Function Calling for AI-Agent Interaction

Study notes for the Course 1 exercise implemented in `src/function_calling_agent.py` (Step 3: Structured Execution via Function Calling APIs).

## Why Function Calling Replaces Manual Output Parsing

Prompting a model to emit fenced JSON blocks (such as ```` ```action ````) is fragile: models can omit fields, wrap JSON in prose, or produce malformed syntax.

Native **function calling** moves tool definitions out of free-form prompt instructions into an explicit `tools` parameter backed by JSON Schema. On every turn, the model returns either:

- **Structured `tool_calls`** — containing the function `name` and JSON-formatted `arguments`.
- **A standard text response** — when no tool execution is needed (or once the task is complete).

## Step-by-Step Breakdown

1. **Define Tool Functions (`list_files`, `read_file`)** — Plain Python functions that implement environment actions and return results or friendly error strings.
2. **Create a Function Registry (`tool_functions`)** — Maps each tool name string to its Python callable for direct dispatch (`tool_functions[tool_name](**tool_args)`).
3. **Define Tool Specifications (`tools`)** — Wraps each tool in `{"type": "function", "function": {"name", "description", "parameters"}}` using JSON Schema (`"type": "object"`, `properties`, `required`).
4. **Simplify `agent_rules`** — Because the API enforces the response structure, the system prompt only needs behavioral rules (e.g., list files before reading them), with no JSON formatting instructions.
5. **Pass `tools=tools` to `completion()`** — Activates function calling in LiteLLM across supported providers.
6. **Extract `tool_calls` and Unpack Arguments** — Read `tool_call.function.name` and `json.loads(tool_call.function.arguments)` directly instead of regex-extracting markdown blocks.
7. **Feed Tool Results Back into `memory`** — Append the assistant message (preserving `tool_calls`) followed by a `{"role": "tool", "tool_call_id": ..., "name": ..., "content": json.dumps(result)}` message for each executed tool call so the loop can continue until the model produces a final text response.

## Key Benefits & What Comes Next

- **Eliminates formatting prompt engineering** and custom markdown/JSON extraction.
- **Uses standardized JSON Schema** for tool contracts and argument types.
- **Supports mixed text and tool execution** naturally in a multi-turn loop.
- **Next step:** Dynamically registering tools with Python decorators to reduce boilerplate when adding new tools.
