# Building a Simple Agent Framework (Parts 1–4)

Study notes for the Course 1 GAME framework implemented in `src/game/core.py` and `src/agent_framework.py`.

## Part 1 — Core GAME Components

The **GAME** architecture separates what changes between agents (**G**oals, **A**ctions, **M**emory, **E**nvironment) from the invariant core agent loop:

- **`Goal` (G)** — `@dataclass(frozen=True)` with `priority: int`, `name: str`, and `description: str`. Replaces monolithic system prompts with modular, sortable instructions covering both *what* to achieve and *how* to act.
- **`Action` & `ActionRegistry` (A)** — `Action` wraps a tool's `name`, `function`, `description`, JSON Schema `parameters`, and `terminal` flag with `execute(**args)`. `ActionRegistry` provides `register(action)`, `get_action(name)`, and `get_actions()` for dynamic dispatch without `if/elif` chains.
- **`Memory` (M)** — Wraps conversation history (`add_memory`, `get_memories(limit=None)`) behind a uniform list-of-dicts interface so storage strategies can change without altering the loop.
- **`Environment` (E)** — Executes actions via `execute_action(action, args)`, wrapping successes (`tool_executed: True`, `result`, ISO-8601 `timestamp`) and exceptions (`tool_executed: False`, `error`, `traceback`).

## Part 2 — Reusable `Agent` Loop, `Prompt`, and `AgentLanguage`

`Agent` composes `goals`, `agent_language`, `action_registry`, `generate_response`, and `environment` around an invariant 6-step `run(user_input, memory=None, max_iterations=50)` loop:

1. **Construct Prompt (`construct_prompt`)** — `AgentLanguage.construct_prompt(actions, environment, goals, memory)` returns a `Prompt(messages, tools, metadata)`.
2. **Generate Response (`prompt_llm_for_action`)** — Calls the injected `generate_response(prompt)` function (e.g., LiteLLM or a scripted responder).
3. **Parse Response (`get_action`)** — `AgentLanguage.parse_response(response)` extracts `{"tool": ..., "args": ...}` and looks up the `Action` in `ActionRegistry`.
4. **Execute Action (`environment.execute_action`)** — Runs the action in `Environment` and captures the structured result.
5. **Update Memory (`update_memory`)** — Appends `{"type": "assistant", "content": response}` and `{"type": "user", "content": json.dumps(result)}`.
6. **Termination Check (`should_terminate`)** — Exits the loop if `action.terminal` is `True` (or when `max_iterations` is reached).

Because only the GAME components change, the exact same `Agent` loop can power completely different agents (such as a file explorer agent and an arithmetic calculator agent).

## Part 3 — File Explorer Agent with `AgentFunctionCallingActionLanguage`

Converting the earlier hardcoded file agent (`src/simple_agent.py`) into the GAME framework replaces conditional loop glue with declarative configuration:

- **Priority-Sorted Goals** — `Explore Files` (`priority=1`) and `Terminate` (`priority=2`).
- **Action Registry** — Registers `list_files` (`terminal=False`), `read_file` (`terminal=False`), and `terminate` (`terminal=True`).
- **`AgentFunctionCallingActionLanguage`** — Sorts goals into a `system` message, maps `Memory` items to chat `role`/`content` messages, wraps each `Action` into an OpenAI/LiteLLM function-calling spec (normalizing `parameters={}` into `{"type": "object", "properties": {}, "required": []}`), and parses `"tool"` / `"tool_name"` JSON payloads with a plain-text fallback to `terminate`.
- **Key Benefits** — Clear separation of concerns, swappable LLM/language adapters, reusable `Agent.run` loop, automatic memory management, and straightforward extensibility when adding new tools or goals.

## Part 4 — `AgentLanguage` and Swappable Communication Strategies

`AgentLanguage` acts as the interpreter between structured GAME components and the LLM's text or tool-calling interface at two points in `Agent.run`:

1. **Stage 1 (`construct_prompt`)** — Combines `format_goals(goals)`, `format_actions(actions)`, and `format_memory(memory)` into a `Prompt(messages, tools, metadata)`.
2. **Stage 2 (`parse_response`)** — Interprets the LLM's response into `{"tool": ..., "args": ...}` so `Agent.get_action` can resolve the target `Action`.

Two concrete implementations demonstrate how swapping `AgentLanguage` changes communication style without modifying the core loop:

- **`AgentJsonActionLanguage`** — Prompts the model to think step by step and emit a fenced ```` ```action ```` JSON block (`tools=[]`), then extracts and parses that JSON block in `parse_response` (raising on missing or malformed blocks). Ideal when preserving visible chain-of-thought reasoning or targeting models without native tool calling.
- **`AgentFunctionCallingActionLanguage`** — Emits OpenAI/LiteLLM `tools` JSON Schema specs (`description[:1024]`, normalizing empty `parameters={}` to an empty object schema) and parses direct JSON tool invocations with a plain-text fallback to `terminate`.

Centralizing prompt formatting and parsing inside `AgentLanguage` makes it easy to experiment with prompt formats, adapt to different LLM providers, and handle parsing errors at the language layer without touching `Agent.run`.
