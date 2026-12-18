---
name: usage-scope-task
description: Turn a request into a tight brief before work starts. The files to read, what is out of scope, one check for done, and the output size. Use before any task bigger than a quick fix, so Codex doesn't spend usage on work nobody asked for.
---

# Scope the task before it starts

Most wasted usage is work nobody needed: extra files read, extra polish, a task that drifted. OpenAI's tips for making limits last: "Control the size of your prompts", "Limit source material" and "Match the output to the need".

## Steps

1. Rewrite the request as this brief and show it to the user before you start:

   ```
   Goal: <one line, the result, not the steps>
   Read: <paths or folders; nothing else unless needed>
   Out of scope: <what not to touch or improve>
   Done when: <one command or check that passes>
   Output: <format and length, e.g. "the diff and 3 lines on what changed">
   Optional, only if time allows: <polish, nice-to-haves>
   ```

2. Ask one question only if the answer changes the plan. Otherwise go.
3. If the approach matters, plan first and wait for a yes. OpenAI: "Ask for a plan when the approach matters."
4. While working, stop and say so when the task starts to grow past the brief. OpenAI: "Narrow or stop the task if it starts doing work you no longer need."
5. Run the "Done when" check, report in the agreed output size, and stop.

## Local or cloud

Run it locally when you can. Codex pricing: "Cloud tasks may use more of your allowance than local messages."

## Don't

- Don't read the whole repo "to understand it" before a small change.
- Don't mix required work and polish in one pass. OpenAI: "Separate required work from optional improvements or polish."
- Don't answer with a long recap of the diff unless the user asked for it.

## References

- references/sources.md: OpenAI's words behind each step.
