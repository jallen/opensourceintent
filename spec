# Pattern Spec

A format for capturing the intent behind what gets built, so anyone with an LLM can reproduce or build on it. Projects that adopt this spec maintain `pattern` and `history` files alongside their code.

## What a pattern is

A pattern is not documentation. It's not a README. It's a compact description of what a tool is and how it works, written so that an LLM can generate a working version from it. Every instance will be different. That's the point.

Pattern files are designed to be portable — someone should be able to copy your `pattern` file with no other context, paste it into an LLM, and get a working version of the tool. This is why patterns are self-contained, why `history` is a flat file rather than relying on git, why `from` includes prose instead of just a link, and why tone matters. You're writing for a stranger with an LLM, not for your teammates.

The way you know a pattern works is by testing it: paste it into a fresh LLM session with no other context, generate from it, and check whether the output matches your intent. Every sentence in the `how` section is a test case — if the generated tool doesn't do what a sentence describes, the sentence is either ambiguous or missing something the LLM needed to be told. This is the core mechanism that makes patterns more than documentation. Bad patterns fail silently — the LLM always produces *something* — so regeneration testing is the only way to catch drift between what you meant and what you wrote. Everything else in this spec — the writing advice, the examples, the anti-patterns — exists to help you write sentences that survive that test.

## The pattern file

The `pattern` file lives in the project root. No dot prefix, no file extension — it's a first-class file, not config. It has four fields in markdown:

```
# [tool name]

## intent
[One or two sentences. What this is and why it exists. Not features, not marketing — the core purpose.]

## how
[How someone uses it, described as interactions. What you do, what happens. Include the non-obvious stuff — the things an LLM wouldn't default to without being told. Deliberate choices about what the tool does and doesn't do belong here. If you chose something over an obvious alternative, say so and say why.]

## tools
[What it's built with. Framework, styling, key libraries. Keep it short.]

## uses
[If this pattern builds on other patterns as components, describe each one as an interface: what goes in, what comes out, what the user experiences. Leave out the referenced pattern's internal decisions — those belong to it, not to you. Then explain where this tool's own decisions take over. Each summary should fit in a short paragraph; if it can't, the dependency is too complex to summarize and you should rethink the boundary. Omit this section if the pattern is self-contained.]

## from
[If this pattern was derived from another, describe the relationship in prose. Name the parent, link to it, and explain what you took and where you diverged. This tells the LLM what already exists so it doesn't drift back toward the parent's approach. Omit this section if the pattern is original.]
```

If the project is published on the web, make `pattern` and `history` accessible at predictable paths relative to the tool — so if someone knows where the tool lives, they can find the pattern by appending `/pattern`. Discoverability matters because the whole point is that strangers can find, copy, and build from your patterns.

### Writing a good pattern

The test of a pattern is whether an LLM can produce something functionally equivalent from it alone. That means:

- **Capture decisions, not implementation.** "Uses a chromatic grid for scale selection because it reveals intervallic relationships" is useful. "The grid is a 12-column CSS grid with 48px cells" is not — let the LLM make that call.
- **Describe interactions, not features.** "Click a note to toggle it in the scale, the sound updates immediately" tells the LLM more than "supports scale editing."
- **Make how verifiable.** Every sentence in `how` is a test case during regeneration, so write sentences you can check by looking at the output. "The background updates live as you adjust either color" is verifiable — you can see whether it does. "The experience feels responsive" is not — it means different things to different people and models. "No submit button, updates are instant" is verifiable. "The UI is clean and minimal" is not. If you can't tell whether the generated tool satisfies a sentence in `how`, rewrite the sentence.
- **Include what you chose not to do.** "No backend, all state in the URL" or "deliberately no save feature" prevents the LLM from over-engineering.
- **Include environmental assumptions.** What the tool requires to run, what it doesn't persist, what it can't rely on. "Opens as a local file with no server," "works without network access," "all state lives in memory, nothing persists on reload." These aren't interactions, but they belong in `how` because they're verifiable and they shape what the LLM builds.
- **Be concise by being selective.** You're not describing everything the tool does — you're describing where the LLM's defaults would diverge from your intent. Specify behaviors it would get wrong without being told, and leave out behaviors it would get right on its own. The contrast checker says "no submit button" because LLMs default to forms. It doesn't say "displays text on screen" because of course it does. If a pattern is longer than the code it describes, you're specifying too many obvious things.

### When to split

If your how section has distinct interactions that don't depend on each other, you're probably describing multiple tools. Split them into separate patterns and use `uses` to compose them back together in a higher-level pattern if needed. The test is whether you could remove a chunk of how and still have a coherent tool — if you can, that chunk is its own pattern.

This matters because a pattern that's too broad won't fail obviously. The LLM will produce something, but it'll be muddled — and you won't know whether the problem was the model or the pattern. One intent, one pattern.

## The history file

The `history` file lives alongside `pattern`. Same convention — no dot, no extension. It's a reverse-chronological record of how the pattern evolved. Every entry includes the full pattern text — each version is a complete prompt that can be regenerated from independently.

Change notes should explain not just what changed but *why* — and specifically, what the regeneration test revealed. "Added live preview" is a feature note. "Added live preview — regeneration produced a form with a submit button, model didn't infer immediate feedback from 'updates as you adjust'" is a pattern note. The second tells you where natural language was ambiguous to an LLM, which makes the pattern more robust over time. It also distinguishes between intent evolution (you wanted something new) and prompt debugging (the LLM kept getting it wrong without explicit guidance). A pattern that's been through several rounds of prompt debugging is battle-tested in a way that a first draft isn't, even if they read identically.

Patterns are short by design, so even ten full versions is a small file. If file size ever becomes a problem, that's the point to reach for git or archive to a separate file — but don't throw away regeneration-ready versions before there's pressure to do so.

Format:

```
## v2 — 2025-03-12
described live preview explicitly — regeneration without it produced a form with a submit button

# [tool name]

## intent
...

## how
...

## tools
...

## uses
...

## from
...

---

## v1 — 2025-03-10
initial version

# [tool name]

## intent
...

## how
...

## tools
...

## uses
...

## from
...
```

The current version is always in `pattern`. Previous versions live in `history`. Don't duplicate the current version in both places.

## Examples

Two worked examples: a simple self-contained tool and a more complex one that uses composition and derivation.

### A simple tool

### pattern (current — v3)

```
# contrast check

## intent
A quick way to check whether two colors have enough contrast for accessible text. Paste or pick two colors and immediately see the ratio and whether it passes WCAG AA and AAA.

## how
Two color pickers side by side, each with a hex input you can type into. The background updates live as you adjust either color, showing sample text rendered in the foreground color on the background color so you can see the actual result, not just a number. The contrast ratio and pass/fail badges for AA and AAA update instantly — no submit button, no delay. Clicking the ratio copies it to clipboard. Swap button between the pickers to flip foreground and background. No saved palettes, no history, no accounts. One screen, one purpose.

## tools
Single HTML file. Vanilla JS. No framework, no build step.
```

### history

```
## v2 — 2025-03-09
added swap and click-to-copy — regeneration of v1 always put colors in separate sections rather than side by side, so also made the "side by side" layout and live preview more explicit

# contrast check

## intent
A quick way to check whether two colors have enough contrast for accessible text. Paste or pick two colors and immediately see the ratio and whether it passes WCAG AA and AAA.

## how
Two color pickers side by side, each with a hex input you can type into. The background updates live as you adjust either color, showing sample text rendered in the foreground color on the background color. The contrast ratio and pass/fail badges for AA and AAA update instantly — no submit button. No saved palettes, no history, no accounts. One screen, one purpose.

## tools
Single HTML file. Vanilla JS. No framework, no build step.

---

## v1 — 2025-03-06
initial version

# contrast check

## intent
A quick way to check whether two colors have enough contrast for accessible text.

## how
Two hex inputs side by side. Type or paste a color, see the contrast ratio and WCAG pass/fail update live. Shows sample text in the chosen colors. No extras — just the check.

## tools
Single HTML file. Vanilla JS.
```

Every version is a complete pattern you could paste into a fresh session and regenerate from. That's the point — you can run the regeneration test against old versions to see how a new model handles the same intent at different levels of refinement. v1's sparse description might produce something better with a smarter model than v2's specificity did with a weaker one. You can't answer that question if old versions are summaries.

### A more complex example

Here's a pattern that uses composition (`uses`) and derivation (`from`), to show how those fields work in practice.

### pattern (current — v1)

```
# palette audit

## intent
Drop in a set of brand colors and instantly see which combinations are accessible for text. A pre-flight check for design systems — catch contrast failures before they ship.

## how
Paste hex values into a text area, one per line, or click an add button to use a color picker. Colors appear as a row of swatches across the top. Below that, a matrix grid showing every foreground/background combination. Each cell in the matrix shows the contrast ratio and AA/AAA pass/fail badges. Cells that fail AA are visually dimmed so the passing combinations stand out. Click any cell to see a full-size preview — sample text at multiple sizes rendered in that foreground/background pair. No backend, no accounts. State lives in the URL as comma-separated hex values so you can share a palette as a link.

## tools
Single HTML file. Vanilla JS. No framework, no build step.

## uses
contrast-check (thickbits.com/contrast-check) — takes two colors, shows a live preview of sample text in those colors, and returns the WCAG AA/AAA contrast ratio with pass/fail. This pattern reimplements that contrast calculation and pass/fail display for every cell in the matrix, but colors come from batch input rather than pickers, and the output is a grid of all combinations rather than a single check.

## from
Inspired by thickbits.com/contrast-check — started as a way to check more than two colors at once without re-entering them one pair at a time. Kept the same WCAG logic and pass/fail display, but shifted from a single-pair tool to an all-pairs matrix. The click-to-preview interaction is new — it solves the problem of seeing actual text rendering at scale without cluttering the matrix.
```

A few things to notice about this pattern:

The `uses` entry summarizes contrast-check as an interface — what goes in (two colors), what comes out (ratio, pass/fail), what the user sees (live preview). It leaves out contrast-check's internal decisions (side-by-side layout, hex inputs, swap button) because those belong to that pattern, not this one. Then it specifies the consumption mode — "reimplements that contrast calculation and pass/fail display" — so the LLM knows to rebuild the logic inline rather than reproduce the UI or just follow similar conventions.

The `from` entry tells a different story — not "I use this as a component" but "I started here and went in a different direction." It explains the motivation (checking more than two colors) and the key divergences (batch input, matrix output, click-to-preview). An LLM reading this knows both where the idea came from and why it's not just a bigger version of the parent.

The `how` section is longer than the contrast checker's because there's more to describe — batch input, matrix grid, cell interaction, URL state. But it's still interactions and decisions, not implementation. Nothing in the pattern specifies how to calculate contrast ratios or how to encode state in the URL.

## What bad patterns look like

The hardest part of writing a pattern isn't the format — it's knowing when you're at the wrong level of abstraction. Here are three failure modes to watch for.

### Too much implementation

```
## how
A 12-column CSS grid where each cell is 48px with 2px gap, background #1a1a1a.
Cells use border-radius: 4px and toggle between #333 (off) and hsl values
mapped to pitch class. Event listeners on mousedown, not click, for
responsiveness. The ratio is calculated using the WCAG relative luminance
formula: L = 0.2126R + 0.7152G + 0.0722B with sRGB linearization.
```

This produces rigid clones instead of functional equivalents. The LLM will faithfully reproduce your pixel values and event listener choices instead of solving the problem. If you regenerated from this pattern a year later with a better model, you'd get the same 48px grid instead of whatever that model would have done better. Capture what the user experiences, not how the DOM is structured.

### Too vague

```
## intent
A color contrast tool.

## how
Let the user pick two colors and show whether they're accessible.
```

This technically describes the contrast checker, but an LLM will fill in every decision itself — and those decisions are where the tool's character lives. You'd get something that works but has none of the specific interactions (live preview, swap, click-to-copy) that make it useful. If the pattern reads like a feature request, it's too vague.

### Too many tools in one

```
## how
Pick two colors and see the contrast ratio. Also includes a palette generator
that suggests accessible color combinations. There's a saved palettes sidebar
where you can name and organize your palettes. Export palettes as CSS variables,
Tailwind config, or Figma tokens.
```

This is three or four tools sharing a pattern. The contrast check, the palette generator, the palette manager, and the exporter are each independent — you could remove any one and the others still work. The LLM will produce something that does all of it badly rather than one thing well. Split them into separate patterns and use `uses` to compose them if you need a tool that brings them together.

## Maintaining patterns

### When to update

Update `pattern` and `history` as the **final step** of a development session, after all changes are settled. Do not update mid-session while iterating. The pattern should reflect the resolved state, not intermediate experiments.

### How to update

The human's job is judgment — what changed and why. The LLM's job is bookkeeping — formatting, versioning, maintaining history. History maintenance is exactly the kind of structured, rule-following task that humans skip when they're tired and LLMs do reliably.

**The human decides:**

1. The session is done and changes are settled.
2. What changed and why — including what the regeneration test revealed (see below).
3. Whether the regeneration test passes.

**The LLM handles:**

1. Reading the current `pattern` and `history`.
2. Drafting a new `pattern` that reflects the current state of the project.
3. Comparing old and new pattern. If the new pattern would produce a noticeably different tool:
   - Prepend the old pattern as a new full-text entry in `history` with the next version number, today's date, and the human's change note.
   - Save the new `pattern`.
4. If the changes are cosmetic — a typo, a grammar fix — update `pattern` directly without a history entry.

**The regeneration test:**

Before committing a version, paste the new pattern into a fresh LLM session with no other context. Verify each sentence in `how` against the generated output. If something doesn't match, revise the pattern and regenerate until it does.

That's the full test, and it's for when you're committing a version. While you're still iterating, a spot-check is enough: if you changed one interaction in `how`, regenerate and check just that interaction against the output without re-verifying everything else. A test that's too expensive to follow consistently won't get followed — and that failure is silent in exactly the same way a bad pattern is.

When regeneration reveals a gap, capture it in the change note. "Added live preview" is a feature note. "Described live preview explicitly — regeneration without it produced a form with a submit button" is a pattern note. The second tells you where natural language failed and how the pattern was hardened against it. Over time, these notes build a record of which phrasings are ambiguous to LLMs, making later patterns more robust from the start.

**A regeneration failure, start to finish:**

You paste the contrast checker v1 pattern into a fresh session:

```
## intent
A quick way to check whether two colors have enough contrast for accessible text.

## how
Two hex inputs side by side. Type or paste a color, see the contrast ratio 
and WCAG pass/fail update live. Shows sample text in the chosen colors. 
No extras — just the check.
```

The LLM generates a tool. You check `how` sentence by sentence:

- *"Two hex inputs side by side."* — The generated tool has two inputs, but they're stacked vertically with a "Check Contrast" button between them. Fail on two counts: not side by side, and there's a submit button the pattern didn't ask for.
- *"Type or paste a color, see the contrast ratio and WCAG pass/fail update live."* — The result only updates when you click the button. "Update live" wasn't specific enough — the LLM defaulted to a form submission pattern. Fail.
- *"Shows sample text in the chosen colors."* — The generated tool shows a colored square, not sample text. Close but wrong — "sample text" was too easy to overlook. Partial fail.
- *"No extras — just the check."* — Passes. It didn't add anything beyond what was described.

Three of four sentences failed. The pattern was too vague. You rewrite `how`:

```
## how
Two color pickers side by side, each with a hex input you can type into. 
The background updates live as you adjust either color, showing sample text 
rendered in the foreground color on the background color so you can see the 
actual result, not just a number. The contrast ratio and pass/fail badges 
for AA and AAA update instantly — no submit button, no delay. No saved 
palettes, no history, no accounts. One screen, one purpose.
```

Regenerate. This time: side by side layout, live updates, actual text rendering, no submit button. Every sentence checks out. That's v2.

The change note writes itself: "described layout, live preview, and sample text rendering explicitly — regeneration of v1 produced a stacked form with a submit button and colored squares instead of text."

### What counts as a new version

A new version means the pattern would produce a different tool. Patterns are prompts — if the prompt changed in a way that would noticeably change the output, that's a new version. This includes adding or removing features, but it also includes describing existing behavior in more detail. Going from "two hex inputs" to "live preview with sample text rendered in the chosen colors" isn't just clearer writing, it's a different tool coming out the other end. Think about your edits from the LLM's perspective.

### The from field

When creating a pattern derived from another, write it as prose that describes the relationship. Name the parent, link to its pattern, and explain what you kept and how you diverged. For example: `from: inspired by thickbits.com/scale-tool — took the scale-selection interaction but replaced the grid with a wheel.` This is useful to an LLM because it's a decision record, not just a pointer. It tells the generator what exists and how this version is different, which prevents it from drifting back toward the parent's approach. If the pattern is original, omit the from section entirely.

### The uses field

`uses` is for composition — when a pattern builds on other patterns as components rather than descending from them. `from` is vertical (where you came from), `uses` is horizontal (what you're built on).

Each `uses` entry must include enough about the referenced pattern that an LLM could produce a reasonable stand-in without ever seeing the original. A bare reference like "uses contrast-check for color validation" breaks portability — the stranger-with-an-LLM scenario fails because they'd need to go find that other pattern.

Summarize each dependency as an interface, not a mini-pattern. Describe what goes in, what comes out, and what the user experiences — but leave out the referenced pattern's internal decisions. Apply the same principle you use for your own pattern: interactions, not implementation. The referenced pattern's choices about layout, event handling, or visual style are its business, not yours.

`uses: contrast-check (thickbits.com/contrast-check) — takes two colors, shows a live preview of sample text in those colors, and returns the WCAG AA/AAA contrast ratio with pass/fail. This pattern reimplements that contrast calculation for every cell in the matrix, but colors come from batch input rather than pickers, and the output is a grid of all combinations rather than a single check.`

Be specific about how your pattern consumes the dependency. "Uses that contrast logic" is ambiguous — does it mean reimplement the calculation, reproduce the visual treatment, or follow the same conventions? Saying "reimplements the contrast calculation" or "reproduces the pass/fail badge display" eliminates the guesswork for the LLM doing the stitching.

Each summary should fit in a short paragraph. If it can't, the dependency is too complex to summarize and you should rethink the boundary — either the referenced pattern needs splitting or you're leaning on too much of it. This also helps with stitching: if every summary is framed as an interface contract, the LLM has clearer guidance on where one piece ends and another begins.

If regeneration produces unexpected results and your pattern has `uses` entries, test the summaries in isolation — ask an LLM to build a stub from just the summary and check that it matches your assumptions about what the dependency does. That's where composition breaks down. The LLM misreads the summary, builds the wrong version of that logic into your tool, and the result looks plausible but wrong. Generating a stub surfaces the mismatch before a stranger hits it.

If the pattern is self-contained, omit the section.

### Tone

Write patterns in plain language. No jargon. Someone who has never seen this project should be able to read the pattern and understand what the tool is, how it works, and what choices were made. Write like you're explaining it to a friend who's about to build their own version.
