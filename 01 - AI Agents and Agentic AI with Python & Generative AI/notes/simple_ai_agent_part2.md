# Building a Simple AI Agent — Part 2 Notes

Study notes for Steps 3 and 4 of the Course 1 agent implemented in `src/simple_agent.py`.

## Step 3: Parsing the Response

Once `generate_response(prompt)` returns raw text from the LLM, `parse_action(response)` turns it into a structured dictionary the loop can dispatch:

1. **Extract the Markdown Block (`extract_markdown_block`)** — Locates the content inside the ```` ```action ... ``` ```` fence (falling back to a generic ```` ``` ... ``` ```` fence or stripped text if un-fenced).
2. **Decode and Validate JSON** — Parses the extracted string with `json.loads(...)` and verifies it is a dictionary containing both `"tool_name"` and `"args"` (with `"args"` as a `dict`).
3. **Self-Healing Error Fallback** — When JSON decoding fails or required keys are missing, `parse_action` returns an `"error"` action (`{"tool_name": "error", "args": {"message": ...}}`). The loop serializes that error back into `memory` as a `user` message, giving the model clear formatting feedback so it can self-correct on the next iteration.

## Step 4: Executing the Action

With a validated `action` dictionary, the loop maps `action["tool_name"]` to predefined Python functions that interact with the environment:

- `"list_files"` -> `list_files()` returns a sorted list of files in the current directory (`{"result": [...]}`).
- `"read_file"` -> `read_file(action["args"]["file_name"])` reads the requested file (or returns an error message if missing/unreadable) and wraps it as `{"result": ...}`.
- `"error"` -> Surfaces the parser's formatting error (`{"error": ...}`) back to the model via `memory`.
- `"terminate"` -> Prints `action["args"]["message"]` to the console and exits the loop.
- Any other `tool_name` -> Returns `{"error": "Unknown action: ..."}` so the model can recover with a valid tool name.

Separating response parsing from tool execution keeps environment access controlled in Python while giving the LLM structured feedback after every step.
