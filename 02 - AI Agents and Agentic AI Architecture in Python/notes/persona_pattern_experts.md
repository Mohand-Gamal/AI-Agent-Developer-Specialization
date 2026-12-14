# Prompting for Expertise with the Persona Pattern

Study notes for the Course 2 exercise implemented in `src/game/llm.py` and `src/persona_expert_agent.py`.

## The Persona Pattern & `prompt_expert`

The **Persona Pattern** instructs an LLM to adopt a well-defined domain expert identity before answering a focused prompt. Implemented via `prompt_expert(action_context, description_of_expert, prompt)` (backed by `game.llm.call_expert`):

1. **LLM Injection via `ActionContext`**: Retrieves `action_context.get("llm")` at runtime so `action_context` never leaks into the tool's LLM-facing JSON Schema.
2. **System-Role Persona Framing**: Sends `{"role": "system", "content": f"Act as the following expert and respond accordingly: {description_of_expert}"}` to anchor perspective, rigor, and vocabulary.
3. **Focused User Prompt**: Supplies `{"role": "user", "content": prompt}` targeting tasks within the expert's domain.

## Dynamic Experts vs. Prebuilt Expert Tools

Just as a project manager can either hire an ad-hoc specialist for an unusual bottleneck or rely on established team leads, an agent can combine both modes:

- **Dynamic Expert Creation (`prompt_expert`)**: Lets the agent synthesize a tailored specialist on demand (e.g., an ML pipeline optimizer for specialized hardware) when novel problems arise.
- **Prebuilt Expert Tools**: Wrap `prompt_expert` with vetted expert backgrounds, domain-specific prompts, and clear tool tags so recurring workflow stages produce consistent, maintainable outputs.

## Prebuilt Software Development Workflow Experts

| Tool | Tag | Expert Persona | Output Focus |
| ---- | --- | -------------- | ------------ |
| `generate_technical_documentation` | `documentation` | Senior Technical Writer (15 yrs) | Overview, architecture, interfaces, examples, edge cases, performance |
| `design_test_suite` | `testing` | Senior QA Engineer (12 yrs) | Unit, integration, E2E, performance, edge cases, test data |
| `perform_code_review` | `code_quality` | Senior Software Architect (20 yrs) | Structure, patterns, performance, error/edge handling, trade-offs |
| `write_feature_announcement` | `communication` | Senior Product Marketing Manager (12 yrs) | Audience-adapted value proposition (`technical` vs. `business`), benefits, CTA |

## Crafting Effective Expert Tools

1. **Establish Concrete Background**: Specify years of experience, core competencies, and quality standards in `description_of_expert`.
2. **Structure the Deliverable**: Use numbered checklists in `prompt` so the expert covers all required facets (e.g., rationale + trade-offs in code reviews, scenarios + expected outcomes in QA plans).
3. **Separate Concerns via Tags**: Indexing each specialist under its own tag (`documentation`, `testing`, `code_quality`, `communication`) keeps tools independently testable and composable via `PythonActionRegistry(tags=...)`.
