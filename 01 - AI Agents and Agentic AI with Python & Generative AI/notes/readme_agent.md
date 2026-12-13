# Putting It All Together — Building a Simple README Agent

Study notes for the Course 1 capstone exercise implemented in `src/readme_agent.py` on top of `src/game/core.py`.

## Purpose & GAME Component Assembly

The README Agent analyzes Python files in a project directory and synthesizes a README by assembling the four GAME components plus `AgentFunctionCallingActionLanguage` into `Agent`:

- **Goals (`create_readme_goals`)** — Two equal-priority (`priority=1`) goals:
  1. `Gather Information`: read each file in the project.
  2. `Terminate`: call `terminate` once all files are read, delivering the README content in `message`.
- **Actions (`create_readme_registry`)** — Three registered capabilities:
  - `list_project_files` (`terminal=False`, `parameters={}`) — returns sorted `.py` filenames in the target directory.
  - `read_project_file` (`terminal=False`, `required=["name"]`) — reads a file's contents.
  - `terminate` (`terminal=True`, `required=[]`) — returns `f"{message}\nTerminating..."` and stops the loop.
- **Agent Language (`AgentFunctionCallingActionLanguage`)** — Formats goals as system messages, presents actions as JSON Schema tool definitions, maintains conversation history from `Memory`, and parses function call responses.
- **Environment (`Environment`)** — Executes local file actions directly and wraps results/errors cleanly.

## Execution Flow Across Iterations

1. **First Iteration** — `Agent` constructs the initial prompt; the model calls `list_project_files`, and `Memory` records the sorted list of `.py` files.
2. **Middle Iterations** — With the file list in context, the model calls `read_project_file` for each file; `Memory` accumulates file contents across turns.
3. **Final Iteration** — Once enough context is gathered, the model synthesizes the README and calls `terminate` to end the loop.

## Modularity & Extension Points

Because the core `Agent.run` loop never changes, the same agent structure can be extended cleanly by swapping individual components:

- Support additional file types or write the README to disk by registering new `Action`s.
- Change documentation style or output structure by updating `Goal` descriptions.
- Target remote repositories by customizing `Environment`, or switch LLM backends/formats by changing `generate_response` or `AgentLanguage`.
