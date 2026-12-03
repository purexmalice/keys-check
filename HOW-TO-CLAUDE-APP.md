# Keys check for the Claude app (claude.ai)

The ChatGPT app and claude.ai can't see your project's files or history, so they can't scan it. They can still walk you through the three moves: keys out of code, spend caps, and rotating a leaked key. Use the paste route below for that, and use an agent (Codex or Claude Code) when you want the project scanned.

## Install it as a skill

1. Download `keys-check.zip` and keep it as a zip. Don't unzip it.
2. In Claude, go to Customize, then Skills.
3. Click the + button, then Create skill, then Upload a skill.
4. Choose `keys-check.zip`. Make sure the Keys check switch is on.
5. If Claude says code execution is off, go to Settings, then Capabilities, and turn on code execution and Create and edit files.
6. Start a new chat and say "run my keys check".

On a work plan, the owner may have turned off custom skills. If you don't see the option, use the paste route below.

## Paste route

1. Open `api-key-lockdown.txt` and copy everything in it.
2. Start a new chat in Claude and paste it.

Never type a password, an API key or a code into the chat. This skill never asks for one.

## Want it to see your files?

Use Claude Code, the Code tab in the Claude desktop app. See `HOW-TO-CLAUDE-CODE.md`.
