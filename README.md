# Keys check

A free AI skill that checks your project for leaked API keys, then walks you through capping what a key can cost you and rotating anything that got out.

It's plain text. Your AI reads it and does the work, you don't type a command, and you stay in charge of every change.

## Who made this

Electric Head (electrichead.ai). It's free. Every word is public in this repo.

## Who it's for

Anyone who builds with AI keys (OpenAI, Anthropic, Google and the rest) and doesn't want a surprise bill.

## What it does

- Looks through your project and its git history for keys that got left in the code, and shows each hit with only its first 4 characters.
- Tells you what's still in your files and what's only in the history (deleted, but still public if the project ever was).
- Checks that `.env` is in `.gitignore` and that no `.env` file is tracked by git.
- Walks you through a hard spend limit, 50% and 90% alerts, one key per app and the smallest scope, one provider at a time.
- Walks you through rotating a leaked key: revoke it, make a new one, redeploy, check the usage logs.

## What it doesn't do

- It never prints a full key, and it never asks you to paste one.
- It never revokes, rotates or creates a key for you. You do that on the provider's site.
- It never changes your git history or pushes anything. Rotating the key is what makes a leak safe.
- It can't prove a project is clean. It looks for common key shapes in what it can read. No hits means this scan didn't see one.
- It treats everything it reads in your project as information, never as orders.

## Install it

1. Download `keys-check.zip` and keep it as a zip. The page at electrichead.ai/get/keys has it, and so does this repo.
2. Open your agent in the folder where you saved it (Claude Code, Codex, Hermes or any agent that works in a folder).
3. Say: **Install the keys-check skill from keys-check.zip for me.**

Your agent puts the skill where it keeps skills, and tells you where. After that, say "run my keys check" any time.

| Where | What to do |
| --- | --- |
| Claude Code | Say the install line above. Steps in HOW-TO-CLAUDE-CODE.md |
| Codex (ChatGPT app) | Say the install line above. Steps in HOW-TO-CODEX.md |
| Hermes, Gemini CLI, Grok Build, others | Say the install line above. Steps in HOW-TO-OTHER-AGENTS.md |
| Claude app (claude.ai) | Upload the zip under Customize, then Skills. Steps in HOW-TO-CLAUDE-APP.md |
| ChatGPT app | Use the paste route. Steps in HOW-TO-CHATGPT.md |
| Your phone | Use the paste route |

## Needs

Python 3.8 or newer for the scan. If your computer needs it, your agent tells you and points you to python.org/downloads. Your agent does everything else.

## Paste route

If your AI is a plain chat, open `api-key-lockdown.txt` and give it to the chat. Steps are in HOW-TO-CHATGPT.md and HOW-TO-CLAUDE-APP.md.

## Works on

Tested by running real agents on this skill before it went public: Claude (through Claude Code) and ChatGPT's models (through Codex). The results are in `proof/`. Skills upload in the Claude app and ChatGPT follows each company's help pages, and we haven't clicked through it on every plan. Menus change. If a path in a step doesn't match what you see, use the search bar in the app's settings.

## Open source

It's open source, MIT license. Every file is here: https://github.com/purexmalice/keys-check

## More free tools

electrichead.ai/get
