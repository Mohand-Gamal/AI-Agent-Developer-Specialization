# Building a Simple AI Agent — Part 3 Notes

Study notes for Steps 5 and 6 of the Course 1 agent implemented in `src/simple_agent.py`.

## Step 5: Updating Memory

After an action executes, `run_agent` appends two messages to `memory`:

- **`assistant` message** — the raw structured response produced by the LLM (capturing what the agent intended to do).
- **`user` message** — `json.dumps(result)` (delivering the tool's output or error feedback back to the model).

Tool outcomes are always fed back with the `user` role so the conversation alternates naturally between model decisions and environment observations. Because every subsequent iteration builds `prompt = agent_rules + memory`, the LLM sees the full trace of prior requests, actions, and results.

## Step 6: Deciding Whether to Continue

At the end of each iteration, the loop evaluates whether to stop or take another step:

- **Explicit termination** — When `action["tool_name"] == "terminate"`, the loop prints `action["args"]["message"]` and breaks out cleanly (after Step 5 records the closing turn in `memory`).
- **Iteration cap (`max_iterations`)** — If the agent exhausts `max_iterations` without calling `terminate`, the `while ... else` branch prints a limit notice and exits safely so the agent cannot loop forever.

## Iterative Adaptation

Keeping memory across iterations allows the agent to adapt dynamically rather than following a hardcoded script:

- If a user asks about a file without specifying its exact name, the agent can run `list_files`, inspect the returned filenames in `memory`, and then call `read_file` or `terminate` to ask/answer appropriately.
- If an invalid response or missing file occurs, the error dictionary stored in `memory` lets the agent adjust its next action—or choose `terminate` if errors persist.
