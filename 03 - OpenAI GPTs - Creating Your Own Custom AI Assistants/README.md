# Course 3: OpenAI GPTs: Creating Your Own Custom AI Assistants

- **Provider:** Vanderbilt University (Coursera)
- **Estimated Time:** 7 hours
- **Status:** Completed

> **Note:** The folder uses ` - ` in place of `:` (`03 - OpenAI GPTs - Creating Your Own Custom AI Assistants`) because Windows does not allow colons in folder names.

## Folder Guide

- `gpts/` — Custom GPT instructions, configurations, and knowledge file references
- `prompts/` — Reusable system prompts and action schemas
- `notes/` — Course notes and assistant design takeaways

## Key Takeaways

- **CAPITAL Conversation Tuning Framework:** Custom GPT interaction style can be systematically configured across seven dimensions—**C**onfidence (Assured/Measured), **A**micability (Friendly/Neutral), **P**rofessionalism (Formal/Casual), **I**nteractivity (Engaging/Informative), **T**ransparency (Open/Discreet), **A**daptability (Adaptive/Consistent), and **L**exicography (Specialized/Universal)—to match the target audience and domain.
- **Reading & Applying Prompt Patterns:** Prompt patterns are defined by **fundamental contextual statements**—the core ideas an LLM must receive—allowing prompts to be freely reworded for different personas or contexts while reliably achieving the same behavioral outcome (e.g., Helpful Assistant, Persona `Act as Persona X` / `Perform task Y`, Template `PATTERN with PLACEHOLDERS` + Markdown, Menu Actions `/command` or `Whenever I type X, you will do Y`, Flipped Interaction `ask me questions to achieve X` until condition `Y` is met, Question Refinement `whenever I ask a question, suggest a better version`, Alternative Approaches `list the best alternate approaches` with pros/cons, and Cognitive Verifier decomposing questions into sub-questions and combining the answers).
- **Benchmark Design & Custom GPT Evaluation:** Robust GPT testing combines "what if" edge-case scenarios, diverse test-case variability (tasks, user profiles, input complexity, adversarial probes), a 6-factor output rubric (reasoning, tone, completeness, accuracy, relevance, safety/compliance), and multi-turn conversational assessment (coherence, continuity, responsiveness, interaction quality, management, evolution).

## Projects & Work

- `notes/capital_framework.md` — Study notes covering the CAPITAL framework for tuning Custom GPT conversational style across all seven dimensions, camera analogies, style trade-offs, and use cases.
- `notes/prompt_patterns.md` — Study notes on reading and adapting prompt patterns via fundamental contextual statements, covering the Helpful Assistant, Persona, Template & Markdown, Menu Actions, Flipped Interaction, Question Refinement, Alternative Approaches, and Cognitive Verifier patterns with examples and variations.
- `notes/benchmark_design.md` — Study notes on designing Custom GPT benchmarks, covering "what if" test scenarios, test-case variability dimensions, output evaluation rubrics, and multi-message conversational characteristics.
