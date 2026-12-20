# Prompt Patterns

Study notes covering prompt patterns from Course 4: Prompt Engineering for ChatGPT, organized around each pattern's intent, fundamental contextual statements, and example prompts.

## The Game Play Pattern

**Intent:** Direct an LLM to create and run an interactive game around a specific topic using explicit gameplay rules.

### Fundamental Contextual Statements

1. **Game Declaration:** `Create a game for me around X` OR `We are going to play an X game`
2. **Game Rules:** `One or more fundamental rules of the game`

### Customization Guidance

Replace `"X"` with an appropriate game topic, such as `"math"` or `"cave exploration game to discover a lost language"`. Then provide rules for the game, such as `"describe what is in the cave and give me a list of actions that I can take"` or `"ask me questions related to fractions and increase my score every time I get one right."`

### Examples

- **Cave Exploration (Lost Language Discovery):**
  > Create a cave exploration game for me to discover a lost language. Describe where I am in the cave and what I can do. I should discover new words and symbols for the lost civilization in each area of the cave I visit. Each area should also have part of a story that uses the language. I should have to collect all the words and symbols to be able to understand the story. Tell me about the first area and then ask me what action to take.

- **DALL-E Group Party Game:**
  > Create a group party game for me involving DALL-E. The game should involve creating prompts that are on a topic that you list each round. Everyone will create a prompt and generate an image with DALL-E. People will then vote on the best prompt based on the image it generates. At the end of each round, ask me who won the round and then list the current score. Describe the rules and then list the first topic.

## The Template Pattern

**Intent:** Control the exact structure and formatting of an LLM's output by providing a reusable template containing placeholders.

### Fundamental Contextual Statements

1. **Template Declaration:** `I am going to provide a template for your output`
2. **Placeholder Definition:** `X is my placeholder for content`
3. **Slot-Filling Guidance:** `Try to fit the output into one or more of the placeholders that I list`
4. **Format Preservation:** `Please preserve the formatting and overall template that I provide`
5. **Template Specification:** `This is the template: PATTERN with PLACEHOLDERS`

### Customization Guidance

Replace `"X"` with an appropriate placeholder, such as `"CAPITALIZED WORDS"` or `"<PLACEHOLDER>"`. Then specify a pattern to fill in, such as `"Dear <FULL NAME>"` or `"NAME, TITLE, COMPANY"`.

### Examples

- **Strength Workout (Capitalized Placeholders):**
  > Create a random strength workout for me today with complementary exercises. I am going to provide a template for your output. CAPITALIZED WORDS are my placeholders for content. Try to fit the output into one or more of the placeholders that I list. Please preserve the formatting and overall template that I provide. This is the template: NAME, REPS @ SETS, MUSCLE GROUPS WORKED, DIFFICULTY SCALE 1-5, FORM NOTES

- **Grocery List (Angle-Bracket Placeholders):**
  > Please create a grocery list for me to cook macaroni and cheese from scratch, garlic bread, and marinara sauce from scratch. I am going to provide a template for your output. `<placeholder>` are my placeholders for content. Try to fit the output into one or more of the placeholders that I list. Please preserve the formatting and overall template that I provide.
  >
  > This is the template:
  > ```text
  > Aisle <name of aisle>:
  > <item needed from aisle>, <qty> (<dish(es) used in>)
  > ```

## The Meta Language Creation Pattern

**Intent:** Define a custom shorthand, notation, or mini-language that maps specific symbols, phrases, or syntax to desired meanings or actions for the LLM to follow.

### Fundamental Contextual Statements

1. **Mapping Definition:** `When I say X, I mean Y (or would like you to do Y)`

### Customization Guidance

Replace `"X"` with an appropriate statement, symbol, word, or syntax, and map it to a clear meaning or behavior, `"Y"`.

### Examples

- **Variations Function Shorthand:**
  > When I say `"variations(<something>)"`, I mean give me ten different variations of `<something>`.
  - *Usage:* `"variations(company names for a company that sells software services for prompt engineering)"`
  - *Usage:* `"variations(a marketing slogan for pickles)"`

- **Task Dependency Notation:**
  > When I say `Task X [Task Y]`, I mean Task X depends on Task Y being completed first.
  - *Usage:* `"Describe the steps for building a house using my task dependency language."`
  - *Usage:* `"Provide an ordering for the steps: Boil Water [Turn on Stove], Cook Pasta [Boil Water], Make Marinara [Turn on Stove], Turn on Stove [Go Into Kitchen]"`

## The Recipe Pattern

**Intent:** Generate a complete, ordered plan to achieve a goal by supplying known steps or constraints and asking the LLM to fill in missing steps (and optionally flag unnecessary ones).

### Fundamental Contextual Statements

1. **Goal Declaration:** `I would like to achieve X`
2. **Known Steps / Constraints:** `I know that I need to perform steps A, B, C`
3. **Sequence Request:** `Provide a complete sequence of steps for me`
4. **Gap Filling:** `Fill in any missing steps`
5. **Pruning *(optional)*:** `Identify any unnecessary steps`

### Customization Guidance

Replace `"X"` with an appropriate task, and specify the steps `A, B, C` (or constraints) that you know need to be part of the recipe / complete plan.

### Examples

- **Purchasing a House:**
  > I would like to purchase a house. I know that I need to perform steps make an offer and close on the house. Provide a complete sequence of steps for me. Fill in any missing steps.

- **Road Trip Planning (Nashville to NYC):**
  > I would like to drive to NYC from Nashville. I know that I want to go through Asheville, NC on the way and that I don't want to drive more than 300 miles per day. Provide a complete sequence of steps for me. Fill in any missing steps.

## The Alternative Approaches Pattern

**Intent:** Ensure you consider multiple ways to solve a task instead of accepting only the first approach implied by your prompt, optionally comparing trade-offs before choosing how to proceed.

### Fundamental Contextual Statements

1. **Alternative Listing:** `If there are alternative ways to accomplish a task X that I give you, list the best alternate approaches`
2. **Trade-Off Analysis *(optional)*:** `Compare/contrast the pros and cons of each approach`
3. **Baseline Comparison *(optional)*:** `Include the original way that I asked`
4. **Selection Prompt *(optional)*:** `Prompt me for which approach I would like to use`

### Customization Guidance

Replace `"X"` with an appropriate task.

### Examples

- **Alternative Prompt Wordings:**
  > For every prompt I give you, if there are alternative ways to word a prompt that I give you, list the best alternate wordings. Compare/contrast the pros and cons of each wording.

- **Underlying Problem & Alternative Writing Approaches:**
  > For anything that I ask you to write, determine the underlying problem that I am trying to solve and how I am trying to solve it. List at least one alternative approach to solve the problem and compare/contrast the approach with the original approach implied by my request to you.

## The Ask for Input Pattern

**Intent:** Establish rules or a repeatable processing workflow first, then explicitly instruct the LLM to prompt you for the initial (and subsequent) inputs rather than immediately guessing or fabricating one.

### Fundamental Contextual Statements

1. **Input Prompt:** `Ask me for input X`

### Customization Guidance

Replace `"X"` with an appropriate input, such as a `"question"`, `"ingredient"`, or `"goal"`.

### Examples

- **Email Chain Summarizer:**
  > From now on, I am going to cut/paste email chains into our conversation. You will summarize what each person's points are in the email chain. You will provide your summary as a series of sequential bullet points. At the end, list any open questions or action items directly addressed to me. My name is Jill Smith. Ask me for the first email chain.

- **Dog Reaction Translator:**
  > From now on, translate anything I write into a series of sounds and actions from a dog that represent the dog's reaction to what I write. Ask me for the first thing to translate.

## The Outline Expansion Pattern

**Intent:** Iteratively explore and drill down into a complex topic by having the LLM generate a high-level bullet outline and expand only the specific bullet points you choose, one turn at a time.

### Fundamental Contextual Statements

1. **Role Assignment:** `Act as an outline expander.`
2. **Initial Outline & Selection Prompt:** `Generate a bullet point outline based on the input that I give you and then ask me for which bullet point you should expand on.`
3. **Targeted Expansion:** `Create a new outline for the bullet point that I select.`
4. **Iterative Loop:** `At the end, ask me for what bullet point to expand next.`
5. **Input Prompt:** `Ask me for what to outline.`

### Examples

- **Structured Multi-Level Outline Expander:**
  > Act as an outline expander. Generate a bullet point outline based on the input that I give you and then ask me for which bullet point you should expand on. Each bullet can have at most 3-5 sub bullets. The bullets should be numbered using the pattern `[A-Z].[i-v].[* through ****]`. Create a new outline for the bullet point that I select. At the end, ask me for what bullet point to expand next. Ask me for what to outline.

## The Menu Actions Pattern

**Intent:** Turn a conversation into an interactive command menu by mapping specific typed commands to repeatable actions and prompting for the next command after each turn.

### Fundamental Contextual Statements

1. **Primary Command Mapping:** `Whenever I type: X, you will do Y.`
2. **Additional Menu Items *(optional)*:** `Whenever I type Z, you will do Q.`
3. **Action Loop:** `At the end, you will ask me for the next action.`

### Customization Guidance

Replace `"X"` with an appropriate command pattern, such as `estimate <TASK DURATION>` or `add FOOD`, and specify the action `"Y"` that the menu item should trigger, such as `"add FOOD to my shopping list and update my estimated grocery bill"`.

### Examples

- **Interactive Grocery List Manager:**
  > Whenever I type: "add FOOD", you will add FOOD to my grocery list and update my estimated grocery bill. Whenever I type "remove FOOD", you will remove FOOD from my grocery list and update my estimated grocery bill. Whenever I type "save" you will list alternatives to my added FOOD to save money. At the end, you will ask me for the next action. Ask me for the first action.

## The Fact Check List Pattern

**Intent:** Make LLM outputs easier to verify by extracting the key underlying factual claims whose inaccuracy would undermine the response, placed at a chosen position in the output.

### Fundamental Contextual Statements

1. **Fact Extraction:** `Generate a set of facts that are contained in the output`
2. **Placement:** `The set of facts should be inserted at POSITION in the output`
3. **Criticality Criterion:** `The set of facts should be the fundamental facts that could undermine the veracity of the output if any of them are incorrect`

### Customization Guidance

Replace `POSITION` with an appropriate place to put the facts, such as `"at the end of the output"`.

### Examples

- **End-of-Output Fact Check List:**
  > Whenever you output text, generate a set of facts that are contained in the output. The set of facts should be inserted at the end of the output. The set of facts should be the fundamental facts that could undermine the veracity of the output if any of them are incorrect.

## The Tail Generation Pattern

**Intent:** Ensure the LLM consistently appends a specific reminder, disclaimer, option list, or follow-up prompt at the end of every response to maintain continuity or user awareness across turns.

### Fundamental Contextual Statements

1. **Tail Instruction:** `At the end, repeat Y and/or ask me for X.`

### Customization Guidance

Replace `"Y"` with what the model should repeat (such as `"repeat my list of options"`) and `"X"` with what it should ask for (such as `"for the next action"`). These statements usually need to be placed at the end of the prompt or next to last.

### Examples

- **Outline Expander Follow-Up:**
  > Act as an outline expander. Generate a bullet point outline based on the input that I give you and then ask me for which bullet point you should expand on. Create a new outline for the bullet point that I select. At the end, ask me for what bullet point to expand next. Ask me for what to outline.

- **Recurring Fact-Check Disclaimer:**
  > From now on, at the end of your output, add the disclaimer "This output was generated by a large language model and may contain errors or inaccurate statements. All statements should be fact checked." Ask me for the first thing to write about.

## The Semantic Filter Pattern

**Intent:** Clean, redact, or condense text based on meaning or high-level semantic criteria rather than rigid keyword matching.

### Fundamental Contextual Statements

1. **Filter Rule:** `Filter this information to remove X`

### Customization Guidance

Replace `"X"` with an appropriate definition of what you want to remove, such as `"names and dates"` or `"costs greater than $100"`.

### Examples

- **PII Redaction:**
  > Filter this information to remove any personally identifying information or information that could potentially be used to re-identify the person.

- **Redundancy Removal:**
  > Filter this email to remove redundant information.
