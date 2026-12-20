# Course 4: Prompt Engineering for ChatGPT

- **Provider:** Vanderbilt University (Coursera)
- **Estimated Time:** 19 hours
- **Status:** Completed

## Folder Guide

- `prompts/` — Prompt templates and pattern collections
- `examples/` — Applied prompt workflows and sample outputs
- `notes/` — Course notes and pattern summaries

## Key Takeaways

- **The Game Play Pattern:** Direct an LLM to create and run an interactive game by declaring the topic (`Create a game for me around X` / `we are going to play an X game`) and specifying one or more fundamental rules governing turns, progression, or scoring.
- **The Template Pattern:** Control the exact structure and formatting of an LLM's output by declaring a template, defining placeholders (`X is my placeholder for content`), instructing the model to fit content into them while preserving formatting, and providing the `PATTERN with PLACEHOLDERS`.
- **The Meta Language Creation Pattern:** Define a custom shorthand, notation, or mini-language by mapping symbols, words, or syntax to intended meanings or actions (`When I say X, I mean Y (or would like you to do Y)`).
- **The Recipe Pattern:** Generate a complete, ordered plan by stating a goal (`I would like to achieve X`), listing known steps or constraints (`I know that I need to perform steps A, B, C`), and asking the model to fill in missing steps (and optionally identify unnecessary ones).
- **The Alternative Approaches Pattern:** Surface better options for a task by asking the model to list the best alternate approaches (`If there are alternative ways to accomplish a task X that I give you, list the best alternate approaches`), optionally comparing pros/cons, including the original request, and prompting you to choose.
- **The Ask for Input Pattern:** Establish a repeatable rule or workflow and explicitly instruct the model to request the next input (`Ask me for input X`) rather than guessing or fabricating one.
- **The Outline Expansion Pattern:** Iteratively drill down into a topic by instructing the model to act as an outline expander, generate a bullet outline, expand only the selected bullet point, ask which bullet to expand next, and start by asking what to outline.
- **The Menu Actions Pattern:** Turn a conversation into an interactive command menu by mapping typed commands to actions (`Whenever I type: X, you will do Y.`), optionally adding more menu items, and asking for the next action at the end of each turn.
- **The Fact Check List Pattern:** Make outputs easier to verify by instructing the model to generate the fundamental facts that could undermine the output's veracity if incorrect and insert them at `POSITION` (e.g., at the end of the output).
- **The Tail Generation Pattern:** Maintain continuity or user awareness across turns by placing an instruction at or near the end of the prompt telling the model what to append (`At the end, repeat Y and/or ask me for X.`).
- **The Semantic Filter Pattern:** Clean, redact, or condense text by meaning rather than exact keywords using a semantic removal rule (`Filter this information to remove X`).

## Projects & Work

- `notes/prompt_patterns.md` — Study notes on Course 4 prompt patterns (covering the Game Play, Template, Meta Language Creation, Recipe, Alternative Approaches, Ask for Input, Outline Expansion, Menu Actions, Fact Check List, Tail Generation, and Semantic Filter patterns with fundamental contextual statements and examples).
