# Building a Simple AI Agent — Part 1 Notes

Study notes for the Course 1 exercise implemented in `src/simple_agent.py`.

## The 6-Stage Agent Loop

An AI agent runs iteratively up to a maximum iteration budget (`max_iterations`) so it can observe tool outputs and decide its next step dynamically:

1. **Construct Prompt** — Combine `agent_rules` (system instructions) with `memory` (conversation and action history).
2. **Generate Response** — Send the prompt to the LLM via `generate_response(prompt)` to get the next structured decision.
3. **Parse Response** — Extract the requested `tool_name` and `args` from the model output (`parse_action`).
4. **Execute Action** — Dispatch to the matching Python tool (`list_files`, `read_file`, `terminate`, or an error handler).
5. **Convert Result to String & Update Memory** — Serialize the tool output with `json.dumps(result)` and append both the assistant's action and the tool result to `memory`.
6. **Continue Loop?** — Stop if the action is `terminate` (or `iterations` reaches `max_iterations`); otherwise increment `iterations` and repeat.

## `agent_rules` + `memory`

- `agent_rules` holds the `system` message prepended on every iteration so the model always sees its available tools, behavioral constraints (e.g., list files before reading), and output format.
- `memory` starts with the initial `user` task and grows each turn with the assistant's action message and a `user` message containing the JSON-serialized tool result. Keeping both lets the model track what it has already tried and observed.

## Separation of Reasoning vs. Execution

- **Reasoning (LLM):** Chooses *which* tool to call, *when* to call it, and *what arguments* to pass based on the current state in `memory`.
- **Execution (Python):** Runs deterministic, predefined tool functions (`list_files`, `read_file`) and returns structured outputs back to the loop, eliminating hardcoded workflow glue code.

## Expected `action` Contract & Part 2 Next Steps

Every LLM turn must return a fenced ```` ```action ```` JSON block:

````markdown
```action
{
    "tool_name": "list_files",
    "args": {}
}
```
````

Part 2 will implement the three remaining stubs in `src/simple_agent.py`:
- `parse_action(response)` — extract and validate the JSON block from ```` ```action ... ``` ```` (returning an `"error"` action on malformed output).
- `list_files()` — inspect the current working directory and return file names.
- `read_file(file_name)` — read and return the requested file's contents.
