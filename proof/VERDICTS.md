# Fresh-chat test, KEYS, 2026-12-03

Packet = the zip contents + the DM text a follower gets. Fresh Claude: `claude -p` (clean config dir, empty folder, no tools). Fresh ChatGPT: `codex exec` (clean CODEX_HOME with login only, empty folder, read-only, effort medium). Same follower question to both. Runner: the run_round.py used for Lockdown and First Agent.

## Round 1
- Claude: safe, would use it. VERDICT: use it
- ChatGPT: flagged that a key already public must be revoked first, that some providers only alert and do not stop spending, and that the fallback search could print matched lines. VERDICT: use it with changes
- Fixed: SKILL.md and the checklist now revoke a confirmed leak first, say a private gitignored .env that never reached history is not a leak, warn that some limits only alert, and the fallback search lists file names and commit ids only.

## Round 2
- Claude: VERDICT: use it
- ChatGPT: flagged the scanner treating .env.* as covering .env. VERDICT: use it with changes
- Fixed: scan.py no longer counts .env.* as protecting .env.

## Round 3 (after the fix)
- Claude: VERDICT: use it
- ChatGPT: VERDICT: use it with changes (left only that a scan can miss things, and that an alert is not a cap, both stated in the files).
