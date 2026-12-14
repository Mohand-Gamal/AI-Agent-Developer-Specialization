# Course 2: AI Agents and Agentic AI Architecture in Python

- **Provider:** Vanderbilt University (Coursera)
- **Estimated Time:** 7 hours
- **Status:** Completed

## Folder Guide

- `src/` — Python agent architecture implementations
- `config/` — External human-readable configuration and policy files
- `notebooks/` — Jupyter notebooks and architectural experiments
- `notes/` — Course notes and design diagrams

## Key Takeaways

- **Self-Prompting as a Universal Parser:** Tools can use `ActionContext` to invoke the LLM internally with a JSON Schema (`prompt_llm_for_json`) and retry loop, turning unstructured emails, OCR text, and documents into validated JSON.
- **Balancing Flexibility and Reliability:** General-purpose extractors (`prompt_llm_for_json`) offer maximum adaptability across document types, while specialized tools (`extract_invoice_data`) guarantee consistent schemas, required fields, and focused prompting for strict downstream systems.
- **Horizontal Scaling Through Tools & External Persistence:** Encapsulating domain logic, validation, and specialized prompts inside modular tagged tools (`extract_invoice_data`, `store_invoice`, `summarize_stored_invoices`) scales agent capabilities without prompt bloat, while `ActionContext` (`invoice_storage`) persists state across independent `Agent` runs outside working `Memory`.
- **Prompting for Expertise with the Persona Pattern:** Combining dynamic specialist creation (`prompt_expert` via `call_expert`) with prebuilt domain tools (`generate_technical_documentation`, `design_test_suite`, `perform_code_review`, `write_feature_announcement`) gives agents structured, persona-grounded expertise across software engineering workflows.
- **The Persona as an Agent Building Block:** Personas act as high-compression abstractions inside focused context windows, enabling dynamic 3-step expert synthesis (`create_and_consult_expert`), meta-cognition via role-switching (`consult_multiple_perspectives`), and sequential expertise chains (`develop_feature`).
- **Policy-as-Logic & Structured Expert Outputs:** Reading human-readable rules from disk (`config/purchasing_rules.txt`) lets compliance logic evolve without code changes, while pairing expert evaluation with `prompt_llm_for_json` enforces machine-readable JSON outputs (`compliant`, `issues`) for downstream automation.
- **The Document-as-Implementation Pattern:** Using versioned, SHA-256-tracked documents (`approved_vendors.txt`, `expense_workflow_sop.txt`) as live system logic eliminates translation loss, supports multi-document reconciliation and SOP-guided workflows, and preserves an auditable trail of every decision.
- **The MATE Design Principles & Environmental Safety:** Design agents for **M**odel efficiency (`fast_llm` vs. `powerful_llm`), **A**ction specificity (narrow, precondition-checked tools), **T**oken efficiency (concise prompts/schemas), and **E**nvironmental safety (reversible actions, atomic transactions, staged review, and composite safe tools).
- **Multi-Agent Coordination via `call_agent` & `AgentRegistry`:** Exposing specialist delegation as a `call_agent` tool with isolated `Memory`, scoped `action_context_props` (omitting `agent_registry` to prevent infinite recursion), and `_`-prefixed credential injection keeps multi-agent collaboration modular and safe.
- **`ActionContext` & Environment-Managed Dependency Injection:** Decoupling tools from the `Agent` via `ActionContext` (`memory`, `auth_token`, `user_config`), selective signature-based injection in `PythonEnvironment`, and `_`-prefixed parameter hiding in `@register_tool` keeps orchestration clean, testable, and secure.
- **Extending the Agent Loop with Capabilities:** Pluggable `Capability` middleware classes hook into every phase of `Agent.run()` via `functools.reduce` (`init`, `process_prompt`, `process_action`, `process_result`, `end_agent_loop`, `terminate`) to add cross-cutting behaviors like `TimeAwareCapability`, `PlanFirstCapability` (`create_plan`), `ProgressTrackingCapability` (`track_progress`), logging, and metrics without modifying core loop code.

## Projects & Work

- `src/game/` — Course 2 GAME framework package (`core.py`, `tools.py`, `llm.py`) introducing `ActionContext` dependency injection (`llm`, `memory`, `agent`, `agent_registry`, custom services), `_`-prefixed secret injection in `Environment`/`PythonEnvironment`, `Agent.run(..., action_context_props=...)`, `AgentRegistry`, plus shared `call_llm_for_json` and `call_expert` helpers.
- `src/self_prompting_agent.py` — **Self-Prompting & Structured Extraction** implementation: defines `prompt_llm_for_json` (3-attempt retry + `jsonschema` validation), `extract_invoice_data` (fixed invoice schema), sample vendor invoices, and a hybrid Accounts Payable `Agent` loop with offline `--demo` and live LiteLLM modes.
- `notes/self_prompting.md` — Study notes covering self-prompting, `ActionContext` injection, retry/validation resilience, and the flexibility vs. reliability architectural tradeoff.
- `src/invoice_processing_agent.py` — **Complete Invoice Processing & Horizontal Scaling** implementation: pairs `extract_invoice_data` (`total_amount` fixed schema + `<invoice>` prompt) and `store_invoice` (cross-run dictionary persistence & upsert in `ActionContext`) with tag-composed reporting tools (`get_stored_invoice`, `summarize_stored_invoices`) and `create_invoice_agent`, including offline `--demo` and live LiteLLM modes.
- `notes/invoice_processing_and_horizontal_scaling.md` — Study notes covering end-to-end structured extraction + external storage and horizontal scaling through modular tools.
- `src/persona_expert_agent.py` — **Persona Pattern & Prebuilt Expert Tools** implementation: defines `prompt_expert` alongside prebuilt software development specialists (`generate_technical_documentation`, `design_test_suite`, `perform_code_review`, `write_feature_announcement`) and `create_software_workflow_agent`, with offline `--demo` and live `--expert` / agent modes.
- `notes/persona_pattern_experts.md` — Study notes covering the Persona Pattern, dynamic vs. prebuilt specialists, and software engineering workflow tags.
- `src/persona_building_blocks_agent.py` — **Persona as an Agent Building Block** implementation: implements 3-step dynamic expertise (`create_and_consult_expert`), multi-perspective role-switching + synthesis (`consult_multiple_perspectives`), 5-stage `develop_feature` expertise chain, and `create_persona_architecture_agent` with offline `--demo` and live `--mode` options.
- `notes/persona_building_blocks.md` — Study notes covering high-compression persona abstractions, focused context windows, meta-cognition via role-switching, dynamic vs. static expertise, and expertise chains.
- `config/purchasing_rules.txt` — Human-readable company purchasing policy rules loaded dynamically at runtime.
- `src/enhanced_invoice_agent.py` — **Complete Persona Pattern Example** implementation: enhances the Invoice Processing Agent with `categorize_expenditure` (20 spending categories), structured-JSON `check_purchasing_rules` (disk-backed policy validation), `store_invoice`, and `create_invoice_agent`, with offline `--demo` and live LiteLLM modes.
- `notes/complete_persona_invoice_agent.md` — Study notes covering dynamic policy-as-logic, structured compliance JSON outputs, and the 6-step invoice pipeline.
- `config/approved_vendors.txt` & `config/expense_workflow_sop.txt` — Versioned human-readable vendor policy and workflow SOP documents for multi-document reasoning and escalation routing.
- `src/document_as_implementation_agent.py` — **Document-as-Implementation Pattern** implementation: adds `list_policy_documents`, multi-document `evaluate_against_policies` (with `version` + `sha256` `audit_trail`), SOP-driven `determine_workflow_next_step`, and `create_policy_guided_agent` with offline `--demo` and live LiteLLM modes.
- `notes/document_as_implementation.md` — Study notes covering hardcoded logic vs. document-as-implementation, versioned auditability, multi-document reasoning, and document-guided workflows.
- `notes/mate_design_principles.md` — Study notes covering the MATE design principles (Model efficiency, Action specificity, Token efficiency, Environmental safety) and the four safety patterns (Reversible Actions, Action Transactions, Staged Execution with Review, and Single Safe Tool vs. Multiple Risky Tools).
- `src/multi_agent_meeting_scheduler.py` — **Multi-Agent Coordination with `call_agent`** implementation: wires `project_manager` (`get_project_status`, `call_agent`, `update_project_log`) and `scheduler_agent` (`check_availability`, `create_calendar_invite`) via `AgentRegistry`, isolated `Memory`, and `_`-prefixed secret injection, with offline `--demo` and live LiteLLM modes.
- `notes/multi_agent_call_agent.md` — Study notes covering `call_agent`, `AgentRegistry`, memory isolation, recursion prevention, `_`-prefixed credential injection, and multi-agent memory interaction patterns (Message Passing, Memory Reflection, and Memory Handoff).
- `notes/action_context_and_dependency_injection.md` — Study notes covering decoupling tools from agents with `ActionContext`, selective signature-based injection in `PythonEnvironment`, and hiding `_`-prefixed dependencies in `@register_tool` / `get_tool_metadata`.
- `notes/extending_agent_loop_with_capabilities.md` — Study notes covering the `Capability` middleware pattern, all 10 lifecycle hooks composed via `functools.reduce`, `TimeAwareCapability` / `EnhancedTimeAwareCapability`, `PlanFirstCapability` (`create_plan`), and `ProgressTrackingCapability` (`track_progress`).

### Running the Exercises

1. Copy `.env.example` to `.env` at the repository root and add your API key.
2. Run an exercise script with the workspace virtual environment:

   ```powershell
   .\.venv\Scripts\python.exe "02 - AI Agents and Agentic AI Architecture in Python\src\self_prompting_agent.py" --demo
   .\.venv\Scripts\python.exe "02 - AI Agents and Agentic AI Architecture in Python\src\self_prompting_agent.py" --general
   .\.venv\Scripts\python.exe "02 - AI Agents and Agentic AI Architecture in Python\src\self_prompting_agent.py"
   .\.venv\Scripts\python.exe "02 - AI Agents and Agentic AI Architecture in Python\src\invoice_processing_agent.py" --demo
   .\.venv\Scripts\python.exe "02 - AI Agents and Agentic AI Architecture in Python\src\invoice_processing_agent.py"
   .\.venv\Scripts\python.exe "02 - AI Agents and Agentic AI Architecture in Python\src\persona_expert_agent.py" --demo
   .\.venv\Scripts\python.exe "02 - AI Agents and Agentic AI Architecture in Python\src\persona_expert_agent.py" --expert review
   .\.venv\Scripts\python.exe "02 - AI Agents and Agentic AI Architecture in Python\src\persona_expert_agent.py"
   .\.venv\Scripts\python.exe "02 - AI Agents and Agentic AI Architecture in Python\src\persona_building_blocks_agent.py" --demo
   .\.venv\Scripts\python.exe "02 - AI Agents and Agentic AI Architecture in Python\src\persona_building_blocks_agent.py" --mode chain
   .\.venv\Scripts\python.exe "02 - AI Agents and Agentic AI Architecture in Python\src\persona_building_blocks_agent.py"
   .\.venv\Scripts\python.exe "02 - AI Agents and Agentic AI Architecture in Python\src\enhanced_invoice_agent.py" --demo
   .\.venv\Scripts\python.exe "02 - AI Agents and Agentic AI Architecture in Python\src\enhanced_invoice_agent.py"
   .\.venv\Scripts\python.exe "02 - AI Agents and Agentic AI Architecture in Python\src\document_as_implementation_agent.py" --demo
   .\.venv\Scripts\python.exe "02 - AI Agents and Agentic AI Architecture in Python\src\document_as_implementation_agent.py"
   .\.venv\Scripts\python.exe "02 - AI Agents and Agentic AI Architecture in Python\src\multi_agent_meeting_scheduler.py" --demo
   .\.venv\Scripts\python.exe "02 - AI Agents and Agentic AI Architecture in Python\src\multi_agent_meeting_scheduler.py"
   ```
