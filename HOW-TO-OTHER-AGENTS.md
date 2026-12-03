# Keys check for Grok Build, Hermes and other agents

Any agent that works in a folder can use this skill.

Official pages:

- Hermes Agent: https://hermes-agent.nousresearch.com/
- Grok Build: https://grok.com/product/build

If an official page asks you to type commands, stop and use Codex (`HOW-TO-CODEX.md`) or Claude Code (`HOW-TO-CLAUDE-CODE.md`) instead.

## Steps

1. Download `keys-check.zip` and keep it as a zip.
2. Open your agent in the folder where you saved it.
3. Say: **Install the keys-check skill from keys-check.zip for me.**

Your agent puts the skill in its own skills folder. If it doesn't have one, it keeps the skill in a `skills/keys-check/` folder inside the folder you opened, and tells you where.

4. Say "run my keys check" any time. If your agent doesn't pick up the skill by name, say: "Read the keys-check SKILL.md and follow it."

Keep the approval prompts on. Read what your agent wants to do before you say yes.
