# The MATE Design Principles & Environmental Safety for AI Agents

Study notes covering the **MATE** framework (**M**odel efficiency, **A**ction specificity, **T**oken efficiency, **E**nvironmental safety) and core safety patterns for real-world agent actions.

## Overview of MATE

| Pillar | Chess Analogy | Core Principle |
| ------ | ------------- | -------------- |
| **M — Model Efficiency** | Choose your pieces wisely | Match LLM size/capability to task complexity instead of routing every subtask to the largest model. |
| **A — Action Specificity** | Control the board | Expose narrow, purpose-built tools with built-in preconditions rather than generic "do-anything" operations. |
| **T — Token Efficiency** | Maximize every move | Keep tool descriptions and prompts concise and ask only for the exact outputs needed. |
| **E — Environmental Safety** | Protect the board state | Guard real-world side effects with reversibility, transactions, staged review, and safe composite tools. |

## 1. Model Efficiency

Use `ActionContext` to supply tiered LLM backends (`fast_llm`, `powerful_llm`) so simple extraction uses a fast, low-cost model while deep analysis uses a higher-capability model:

```python
@register_tool(description="Extract basic contact information from text")
def extract_contact_info(action_context: ActionContext, text: str) -> dict:
    response = action_context.get("fast_llm")(Prompt(messages=[
        {"role": "system", "content": "Extract contact information in JSON format."},
        {"role": "user", "content": text},
    ]))
    return json.loads(response)

@register_tool(description="Analyze complex technical documentation")
def analyze_technical_doc(action_context: ActionContext, document: str) -> dict:
    response = action_context.get("powerful_llm")(Prompt(messages=[
        {"role": "system", "content": "Identify potential process contradictions that could cause failures."},
        {"role": "user", "content": document},
    ]))
    return json.loads(response)
```

## 2. Action Specificity

Generic tools (`update_calendar(event_id, updates: dict)`) invite unintended mutations. Specific tools narrow the action surface and enforce invariants directly in Python:

- `reschedule_my_meeting(action_context, event_id, new_start_time, new_duration_minutes)`:
  - Verifies `event.organizer == action_context.get("user_email")`.
  - Rejects timestamps in the past (`datetime.fromisoformat(new_start_time) < datetime.now()`).
  - Restricts updates strictly to start time and duration.

## 3. Token Efficiency

Verbose tool docstrings and over-broad prompts inflate both **input tokens** (tool schemas + instructions) and **output tokens** (unrequested analysis):

- **Inefficient**: Asking for monthly trends, seasonal patterns, product categories, regional variations, and customer segments when only three metrics are needed.
- **Efficient**: Keep descriptions brief and list exact deliverables:
  ```text
  1. Calculate YoY growth
  2. Identify top 3 trends
  3. Flag significant anomalies
  ```

## 4. Environmental Safety Patterns

### Pattern 1: Reversible Actions

Capture enough state during execution (`args`, `result`, `timestamp`) to undo an operation later—or issue a compensating action (such as a follow-up correction) when an effect cannot be strictly undone:

```python
class ReversibleAction:
    def __init__(self, execute_func, reverse_func):
        self.execute = execute_func
        self.reverse = reverse_func
        self.execution_record = None

    def run(self, **args):
        result = self.execute(**args)
        self.execution_record = {
            "args": args,
            "result": result,
            "timestamp": datetime.now().isoformat(),
        }
        return result

    def undo(self):
        if not self.execution_record:
            raise ValueError("No action to reverse")
        return self.reverse(**self.execution_record)
```

### Pattern 2: Transaction Management

Group related `ReversibleAction` steps into an `ActionTransaction` (`add`, `execute`, `rollback`, `commit`) so multi-step workflows are atomic: if any step fails mid-flight, `rollback()` calls `undo()` across all previously executed steps in **reverse order** to prevent partial/inconsistent external state.

### Pattern 3: Staged Execution with Review

Use `StagedActionEnvironment` to run read-only checks immediately (`check_availability`, `draft_message`) while queuing mutating operations (`create_event`, `send_email`) into a staged `ActionTransaction`. A higher-capability reviewer LLM and/or human gate inspects the full staged plan for necessity, unintended consequences, ordering, and policy safety before `execute()` and `commit()` run.

### Pattern 4: Single Safe Tool vs. Multiple Risky Tools

Splitting workflows into small, unconstrained primitives (`create_calendar_event`, `send_email`, `update_event`) shifts orchestration and safety burdens onto the LLM—risking orphaned emails, skipped availability checks, or broken invariants.

Encapsulating the entire workflow inside a single comprehensive tool (`schedule_team_meeting`) enforces safety by construction:

1. Validate bounds (`15 <= duration_minutes <= 120`, `len(attendees) <= 10`).
2. Verify all attendees exist.
3. Check calendar availability before creating any event.
4. Create the event and send notifications in the required sequence.
5. Handle error and no-availability states consistently.
