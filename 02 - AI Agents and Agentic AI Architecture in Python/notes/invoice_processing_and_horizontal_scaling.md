# Complete Structured Extraction & Horizontal Scaling Through Tools

Study notes for the Course 2 exercise implemented in `src/game/core.py`, `src/game/llm.py`, and `src/invoice_processing_agent.py`.

## Complete Invoice Processing Workflow

Combining specialized extraction with external persistence creates a complete, modular pipeline:

1. **`extract_invoice_data(action_context, document_text)`**:
   - Enforces a fixed `invoice_schema` (`required: ["invoice_number", "date", "total_amount"]`, plus optional `vendor` and `line_items`).
   - Wraps the raw text in `<invoice>...</invoice>` tags inside a focused step-by-step extraction prompt and delegates to `call_llm_for_json`.
   - Note: Schema enforcement guarantees structural consistency, though additional production checks (e.g., line-item sum verification) are still recommended to catch LLM hallucinations.
2. **`store_invoice(action_context, invoice_data)`**:
   - Reads `invoice_storage` from `ActionContext` (initializing and attaching a dict on `action_context.properties["invoice_storage"]` if absent).
   - Validates that `invoice_number` is present and upserts `storage[invoice_number] = invoice_data`.
   - Stores state **outside working `Memory`**, allowing processed invoices to persist across independent `agent.run(...)` invocations.
3. **`create_invoice_agent(...)`**:
   - Pairs `Persona` and `Process Invoices` `Goal` definitions with `PythonActionRegistry(tags=...)`, `PythonEnvironment()`, `AgentFunctionCallingActionLanguage()`, and `generate_response`.

## Horizontal Scaling of Agents Through Tools

Rather than growing a monolithic system prompt when adding capabilities (which causes prompt bloat and conflicting instructions), agents scale **horizontally** by encapsulating capabilities inside modular tools.

### Encapsulating Complexity in Tools

- **Abstraction of Domain Knowledge**: `extract_invoice_data` hides invoice-format heuristics and schema rules from the agent's core `Goal`s.
- **Separation of Concerns**: Extraction (`document_processing`), persistence (`storage`), and querying (`reporting`) remain cleanly separated so the agent focuses on high-level orchestration.
- **Focused Prompting**: Specialized prompt engineering lives inside the tool rather than cluttering top-level instructions.

### Maintainability and Adaptability

- **Independent Development**: Individual tools can be written, tested, and refined without changing the agent's core loop or goals.
- **Versioning & Upgrades**: Replacing dictionary storage inside `store_invoice` with SQL/NoSQL persistence requires zero changes to `create_invoice_agent`'s `Goal`s.
- **Plug-and-Play Composition**: Tag-based filtering via `PythonActionRegistry(tags=...)` composes specialized or extended agents (for example, adding `reporting` tools like `summarize_stored_invoices` and `get_stored_invoice`) without altering existing goals.

### Practical Implementation Considerations

| Consideration | Architectural Practice |
| ------------- | ---------------------- |
| **Discoverability** | Write clear docstrings, parameter types, and tags (`document_processing`, `storage`, `reporting`). |
| **Error Handling** | Validate inputs early (e.g., missing `invoice_number`) and return actionable errors instead of silently corrupting state. |
| **Instrumentation** | Log tool inputs, results, and retries to monitor extraction quality and agent tool selection. |
| **Contextual Awareness** | Use `ActionContext` to share state (`invoice_storage`) and runtime services (`llm`) cleanly across tools and runs. |
