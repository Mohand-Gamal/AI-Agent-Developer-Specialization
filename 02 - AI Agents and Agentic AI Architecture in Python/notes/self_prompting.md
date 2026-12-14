# Self-Prompting & Structured Data Extraction

Study notes for the Course 2 exercise implemented in `src/game/core.py`, `src/game/tools.py`, and `src/self_prompting_agent.py`.

## Self-Prompting as a Universal Parser

When an agent automates workflows such as accounts payable processing, inputs arrive in inconsistent formats (plain-text emails, OCR text from scanned images, PDF text exports). Writing brittle regex or vendor-specific parsers does not scale. Through **self-prompting**, a tool invokes the LLM internally to read unstructured text and convert it into validated JSON matching a target schema.

## Anatomy of `prompt_llm_for_json`

`prompt_llm_for_json(action_context, schema, prompt)` acts as a reusable bridge between unstructured text and programmatic downstream APIs:

1. **Dependency Injection via `ActionContext`**: Retrieves the LLM callable with `action_context.get("llm")`. Because `action_context` is skipped by `@register_tool` (`_SKIPPED_PARAMS`), it is never exposed in the LLM-facing tool schema; `Environment.execute_action` injects it automatically at runtime.
2. **Schema-Enforcing System Prompt**: Instructs the LLM to adhere strictly to `json.dumps(schema, indent=4)` and return output inside a ```` ```json ```` markdown block.
3. **Flexible Response Parsing**: Extracts JSON from ```` ```json ... ``` ```` (or generic ```` ``` ... ``` ````) fences while also supporting raw JSON output.
4. **Parsing & Schema Validation**: Parses with `json.loads` and validates structure/required fields with `jsonschema.validate(instance=parsed, schema=schema)`.
5. **Retry Resilience**: Retries up to 3 attempts on extraction, JSON syntax, or schema validation failures, raising the error only after the final attempt.

## Plain Prompting vs. Function Calling

While structured extraction can also be implemented via native function calling, plain prompting with an explicit JSON Schema works across any text-capable LLM and keeps the extraction mechanism portable.

## Balancing Flexibility and Reliability

Choosing between a general-purpose extractor and specialized extractors is a core architectural tradeoff:

| Dimension | General-Purpose (`prompt_llm_for_json`) | Specialized (`extract_invoice_data`) |
| --------- | --------------------------------------- | ------------------------------------ |
| **Schema** | Dynamically supplied per call | Fixed, versioned schema inside the tool |
| **Consistency** | Can drift across calls or miss fields | Guaranteed structure & required fields (`invoice_number`, `date`, `amount`) |
| **Prompting** | Generic schema instruction + caller prompt | Domain-tuned guidance (e.g., where to locate `Invoice #`, `Tax ID`, line items) |
| **Maintenance** | One tool handles many document types | Requires one tool per critical document type |
| **Best Used For** | Ad-hoc extraction, prototyping, rare formats | Production pipelines & strict database/API contracts |

### The Hybrid Pattern

In practice, production agents combine both approaches:
- Use **specialized tools** (`extract_invoice_data`) for high-volume, business-critical documents feeding strict downstream systems (such as an accounting database).
- Keep **`prompt_llm_for_json`** available as a fallback for ad-hoc tasks (meeting emails, customer support triage, or unfamiliar document layouts).
