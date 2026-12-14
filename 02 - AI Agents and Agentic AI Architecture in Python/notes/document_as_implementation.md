# The Document-as-Implementation Pattern

Study notes for the Course 2 architecture concepts implemented in `config/approved_vendors.txt`, `config/expense_workflow_sop.txt`, and `src/document_as_implementation_agent.py`.

## Hardcoded Logic vs. Document-as-Implementation

Translating business policies into Python code creates translation loss, maintenance lag when policy docs drift from code, developer bottlenecks (knowledge silos), and validation difficulties. Treating human-readable documents directly as runtime logic resolves these issues:

| Benefit | How It Works |
| ------- | ------------ |
| **Direct Use of Human Knowledge** | The policy or SOP text itself drives LLM reasoning without manual code translation. |
| **Dynamic Updates Without Code Changes** | Editing `purchasing_rules.txt` takes effect immediately on the next execution with zero code changes or redeployment. |
| **Organizational Alignment** | Finance, legal, compliance, and HR teams maintain their own source-of-truth documents directly. |
| **Traceability & Transparency** | Recording document `version` and `sha256` digests in `audit_trail` / `sop_audit` links every agent decision to the exact policy snapshot used. |

## Beyond Basic File Loading

- **Knowledge Bases & Wikis**: Pull live policy articles from internal wikis or document management systems at runtime.
- **Versioned Documents**: Parse `Version:` metadata and compute content hashes (`load_policy_document`) for compliance and audit trails.
- **Multi-Document Reasoning**: Reconcile multiple policies in one pass (`evaluate_against_policies` across `purchasing_rules.txt` and `approved_vendors.txt`).
- **Document-Guided Workflows**: Drive escalation and routing steps directly from human-authored SOPs (`determine_workflow_next_step` reading `expense_workflow_sop.txt`).

## Real-World Applications & 5-Step Implementation Checklist

Common domains include regulatory compliance systems, clinical healthcare protocols, HR policy enforcement, and customer support knowledge bases.

1. Identify human-readable documents containing decision-making knowledge.
2. Treat those documents as the shared interface between domain experts and AI systems.
3. Load the current versioned documents dynamically at runtime.
4. Frame document boundaries, versions, and request context clearly in the prompt.
5. Enforce structured JSON outputs (`call_llm_for_json`) with audit metadata so downstream systems can act on decisions reliably.
