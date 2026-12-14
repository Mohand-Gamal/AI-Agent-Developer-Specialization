# Extending the Agent Loop with Capabilities

Study notes on the **Capability Pattern** for extending an `Agent` loop cleanly without modifying its core execution code.

## The Capability Pattern

While tools give an agent discrete actions to invoke, a **Capability** works like middleware in a web framework—encapsulating cross-cutting adaptations (time awareness, logging, Prometheus metrics, DB connection lifecycles) as pluggable objects attached to `Agent(..., capabilities=[...], max_iterations=..., max_duration_seconds=...)`.

Inside `Agent.run()`, capabilities are applied sequentially across each phase using `functools.reduce` (for example, `TimeAwareCapability` prepends the current time to a prompt, and `LoggingCapability` logs the enhanced prompt right before the LLM call).

## Capability Lifecycle Hooks

| Hook | Signature | When Called & Purpose |
| ---- | --------- | --------------------- |
| `init` | `init(self, agent, action_context) -> dict` | Once at `Agent.run()` startup; initialize resources or seed starting `Memory`. |
| `start_agent_loop` | `start_agent_loop(self, agent, action_context) -> bool` | Start of each loop iteration; check preconditions or pacing gates. |
| `process_prompt` | `process_prompt(self, agent, action_context, prompt) -> Prompt` | Right before sending `Prompt` to the LLM; inject dynamic context (e.g., live timestamp). |
| `process_response` | `process_response(self, agent, action_context, response) -> str` | After receiving raw LLM output, before parsing; inspect or normalize response text. |
| `process_action` | `process_action(self, agent, action_context, action) -> dict` | After parsing the response into an action dict; validate or attach execution metadata. |
| `process_result` | `process_result(self, agent, action_context, response, action_def, action, result) -> Any` | After executing the action; transform results or attach timing/audit metadata. |
| `process_new_memories` | `process_new_memories(self, agent, action_context, memory, response, result, memories) -> List[dict]` | Before writing new items to `Memory`; filter or enrich stored entries. |
| `end_agent_loop` | `end_agent_loop(self, agent, action_context)` | End of each iteration; per-step logging or cleanup. |
| `should_terminate` | `should_terminate(self, agent, action_context, response) -> bool` | Check custom termination conditions (e.g., max duration or capability signal). |
| `terminate` | `terminate(self, agent, action_context) -> dict` | Once when the agent shuts down; flush buffers or close connections. |

## Composing Capabilities on `Agent`

```python
agent = Agent(
    goals=[
        Goal(
            name="scheduling",
            description="Schedule meetings considering current time and availability",
        )
    ],
    agent_language=AgentJsonActionLanguage(),
    action_registry=registry,
    generate_response=generate_response,
    environment=PythonEnvironment(),
    capabilities=[
        TimeAwareCapability(),
        LoggingCapability(log_level="INFO"),
        MetricsCapability(metrics_server="prometheus:9090"),
    ],
)
```

## Reference Example: `TimeAwareCapability` & `EnhancedTimeAwareCapability`

`TimeAwareCapability` makes scheduling and deadline reasoning accurate without touching `Agent.run()`:

1. **`init()`**: Reads `time_zone` from `action_context.get("time_zone", "America/Chicago")` using `zoneinfo.ZoneInfo`, formats both ISO (`%Y-%m-%dT%H:%M:%S%z`) and human-readable timestamps, and records an initial system message in `action_context.get_memory()`.
2. **`process_prompt()`**: Prepends the live current time to `prompt.messages[0]` (or inserts a leading system message if absent), preserving `prompt.tools` and `prompt.metadata` when returning `Prompt(messages=messages, tools=prompt.tools, metadata=prompt.metadata)`.

`EnhancedTimeAwareCapability` subclasses `TimeAwareCapability` to add action-level telemetry:

- **`process_action()`**: Stamps `action["execution_time"]` with the timezone-aware ISO timestamp before execution.
- **`process_result()`**: Computes `result["action_duration"]` (in seconds) when `result` is a `dict` by subtracting `execution_time` from completion time.

## Plan First Capability (`PlanFirstCapability`)

Enforcing strategic thinking before tool execution stops an agent from jumping prematurely into actions:

1. **Prompt Upfront**: When `init()` runs on the first invocation (`self.first_call`), generate a step-by-step execution plan using the task in `Memory` and the available tools in `ActionRegistry`.
2. **Store in Memory**: Append the generated plan to `Memory` (default `plan_memory_type="system"`) prefixed with `"You must follow these instructions carefully to complete the task:\n"`.
3. **Guide Execution**: The agent references that numbered plan across every subsequent iteration, keeping tool selection aligned with the overall strategy.

```python
class PlanFirstCapability(Capability):
    def __init__(self, plan_memory_type: str = "system", track_progress: bool = False):
        super().__init__(
            name="Plan First Capability",
            description="The Agent will always create a plan and add it to memory",
        )
        self.plan_memory_type = plan_memory_type
        self.first_call = True
        self.track_progress = track_progress

    def init(self, agent, action_context: ActionContext) -> None:
        if self.first_call:
            self.first_call = False
            plan = create_plan(
                action_context=action_context,
                memory=action_context.get_memory(),
                action_registry=action_context.get_action_registry(),
            )
            action_context.get_memory().add_memory({
                "type": self.plan_memory_type,
                "content": (
                    "You must follow these instructions carefully to complete the task:\n"
                    + plan
                ),
            })
```

### The `create_plan` Tool

`create_plan` gathers every registered tool name/description from `action_registry.get_actions()` and all `user`/`system` entries from `memory.items`, then asks the LLM (`prompt_llm`) to break the task into numbered, actionable steps specifying what to do, which tool(s) to call, required inputs, and expected outcomes:

```python
@register_tool(tags=["planning"])
def create_plan(
    action_context: ActionContext,
    memory: Memory,
    action_registry: ActionRegistry,
) -> str:
    """Create a detailed execution plan based on the task and available tools."""
    tool_descriptions = "\n".join(
        f"- {action.name}: {action.description}"
        for action in action_registry.get_actions()
    )
    memory_content = "\n".join(
        f"{m['type']}: {m['content']}"
        for m in memory.items
        if m["type"] in ["user", "system"]
    )
    prompt = f"""Given the task in memory and the available tools, create a detailed plan.
...
Available tools:
{tool_descriptions}

Task context from memory:
{memory_content}"""
    return prompt_llm(action_context=action_context, prompt=prompt)
```

### Example Output & Usage

For a Q4 sales analysis task, `create_plan` produces a structured 5-step sequence (`1. Data Validation` via `validate_data()` -> `2. Initial Analysis` via `analyze_data()` -> `3. Trend Identification` via `find_patterns()` -> `4. Visualization` via `create_visualization()` -> `5. Report Generation` via `generate_report()`), configured on the agent via:

```python
agent = Agent(
    goals=[Goal(name="analysis", description="Analyze sales data and create a report")],
    capabilities=[PlanFirstCapability(track_progress=True)],
    # ... language, registry, generate_response, environment
)
result = agent.run("Analyze our Q4 sales data and create a report")
```

## Progress Tracking Capability (`ProgressTrackingCapability`)

While `PlanFirstCapability` creates a forward plan once in `init()`, complex workflows also benefit from periodic self-reflection at `end_agent_loop()`—enabling a **plan -> act -> evaluate -> adjust** cycle rather than blindly following stale assumptions.

### The `track_progress` Tool

Evaluates the task, available tools, and `user`/`system` memory items to report accomplishments, blockers, next steps, and recommended tool usage:

```python
@register_tool(tags=["prompts"])
def track_progress(
    action_context: ActionContext,
    _memory: Memory,
    action_registry: ActionRegistry,
) -> str:
    """Generate a progress report based on the current task, available tools, and memory context."""
    tool_descriptions = "\n".join(
        f"- {action.name}: {action.description}"
        for action in action_registry.get_actions()
    )
    memory_content = "\n".join(
        f"{m['type']}: {m['content']}"
        for m in _memory.items
        if m["type"] in ["user", "system"]
    )
    prompt = f"""Given the current task and available tools, generate a progress report.
Think through this step by step:
1. Identify the key components of the task and the intended outcome.
2. Assess the progress made so far based on available information.
3. Identify any blockers or issues preventing completion.
4. Suggest the next steps to move forward efficiently.
5. Recommend any tool usage that might help complete the task.

Available tools:
{tool_descriptions}

Task context from memory:
{memory_content}"""
    return prompt_llm(action_context=action_context, prompt=prompt)
```

### `ProgressTrackingCapability` Implementation & Usage

```python
class ProgressTrackingCapability(Capability):
    def __init__(self, memory_type: str = "system", track_frequency: int = 1):
        super().__init__(
            name="Progress Tracking",
            description="Tracks progress and enables reflection after actions",
        )
        self.memory_type = memory_type
        self.track_frequency = track_frequency
        self.iteration_count = 0

    def end_agent_loop(self, agent, action_context: ActionContext) -> None:
        self.iteration_count += 1
        if self.iteration_count % self.track_frequency != 0:
            return

        memory = action_context.get_memory()
        action_registry = action_context.get_action_registry()
        progress_report = track_progress(
            action_context=action_context,
            _memory=memory,
            action_registry=action_registry,
        )
        memory.add_memory({
            "type": self.memory_type,
            "content": f"Progress Report (Iteration {self.iteration_count}):\n{progress_report}",
        })
```

```python
agent = Agent(
    goals=[Goal(name="data_processing", description="Process and analyze customer feedback data")],
    capabilities=[ProgressTrackingCapability(track_frequency=2)],
    # ... language, registry, generate_response, environment
)
```

### Tradeoffs & Why End-of-Loop Reflection Helps

- **Overhead vs. Resilience**: Adds one extra LLM call per tracked iteration; tune `track_frequency` (e.g., every 2 iterations) to balance latency/token cost against course-correction accuracy.
- **Fresh Observations**: Running at `end_agent_loop()` ensures the agent evaluates the impact of its most recent action using up-to-date memory rather than initial assumptions.
- **Persistent Audit Trail & Next-Step Guidance**: Stored progress reports guide subsequent iterations so the agent avoids repeating completed steps, resolves blockers early, and follows recommended tool calls.
