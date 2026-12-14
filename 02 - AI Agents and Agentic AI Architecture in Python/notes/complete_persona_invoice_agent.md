# A Complete Persona Pattern Example — Enhanced Invoice Processing Agent

Study notes for the Course 2 exercise implemented in `config/purchasing_rules.txt` and `src/enhanced_invoice_agent.py`.

## Enhancing the Invoice Pipeline with Expert Personas

Building on structured extraction and dictionary persistence, the enhanced Invoice Processing Agent delegates specialized business decisions to focused expert tools:

1. **`categorize_expenditure(action_context, description)`** (`tags=["invoice_processing", "categorization"]`):
   - Consults a senior financial analyst persona (`prompt_expert`) to classify a one-sentence expense summary into one of 20 predefined corporate spending categories (`Office Supplies` through `Miscellaneous`).
2. **`check_purchasing_rules(action_context, invoice_data)`** (`tags=["invoice_processing", "validation"]`):
   - Loads company purchasing rules dynamically from `config/purchasing_rules.txt` (falling back to `"No rules available. Assume all invoices are compliant."` if missing).
   - Evaluates the extracted `invoice_data` against the policy text as a corporate procurement compliance officer.

## Human-Readable Policy-as-Logic

Externalizing business rules to `config/purchasing_rules.txt` decouples policy updates from Python code:

- Finance or procurement teams can edit thresholds and requirements in plain English (e.g., `$5,000` pre-approval, approved IT vendors, travel justifications, `$10,000` consulting SOWs) without touching agent code.
- At runtime, `_load_purchasing_rules` injects the current file contents directly into the compliance prompt.

## Structured JSON Outputs vs. Free-Text Evaluations

While free-text compliance commentary is informative for humans, downstream automation requires deterministic structure:

- `check_purchasing_rules` switches from free text to `prompt_llm_for_json` (`game.llm.call_llm_for_json`) with `validation_schema`:
  - `compliant` (`boolean`, required)
  - `issues` (`string`, required)
- Enforcing this schema guarantees that violations can be logged to databases, trigger approval workflows, or feed compliance dashboards reliably.

## 6-Step Agent Orchestration Flow

`create_invoice_agent()` equips `Agent` with `extract_invoice_data`, `categorize_expenditure`, `check_purchasing_rules`, `store_invoice`, and `terminate`:

1. Extract key invoice details (`vendor`, `total_amount`, `line_items`).
2. Generate a one-sentence expenditure summary.
3. Categorize the expenditure via `categorize_expenditure`.
4. Validate policy compliance via `check_purchasing_rules`.
5. Persist the enriched invoice (including category and compliance result) via `store_invoice`.
6. Return a clear processing summary via `terminate`.
