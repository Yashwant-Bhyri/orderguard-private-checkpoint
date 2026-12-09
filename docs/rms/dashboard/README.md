# Fieldnotes: OrderGuard founder board

A read-only view of reported work on this Mac. It does **not** start agents, send messages, inspect processes, inspect private conversations, or verify whether a worker is still running.

## Start

From this directory, run `python3 -B serve.py --port 8765` and open **http://127.0.0.1:8765/** on the same Mac. Leave that command running; Ctrl-C stops it. If the Mac sleeps, the page is unavailable until it wakes. No dependencies, external fonts, analytics or hosting are used. Do not forward the port or put it behind a public proxy.

- **Overview:** the last founder brief, your requested decisions, next checkpoint, component lanes, and expandable reported rosters.
- **Team journal:** timestamped, attributed briefs. Find by text, lane or category. Categories include tests & findings, issues & blockers, decisions & debates, and plans.
- **Reading room:** selected project documents rendered as inert text. A missing optional checkpoint is shown as unavailable.

The board reloads data about every 20 seconds while the tab is active, or immediately with **Refresh now**. The browser timezone is used. The prominent timestamp belongs to the originating status report, not the refresh. A report older than an hour is marked. Disconnecting preserves the last display with an explicit warning.

## Reporting contract

Only write material intended for the founder, never keys, system prompts, private deliberation, conversation dumps, or raw runtime logs. The local workers or coordinator update these two files beside the server:
- `status.json`: `{updated_at, headline, founder_ask, next_checkpoint, lanes:[{id,name,state,summary,next,agents:[{name,role,state}]}]}`.
- `reports.jsonl`: one UTF-8 JSON object per line: `{at,lane,agent,kind,title,summary}`. Use timezone-qualified ISO 8601 times and specific evidence. Classify using `plan`, `test`, `finding`, `debate`, `decision`, `review`, `issue`, or `blocker`. The journal reads the most recent 1,000 records or 1 MiB. A malformed line is skipped with a count, not silently accepted.

`GET /api/board` returns allowlisted data fields, warnings and document availability. Only GET and HEAD are supported. Document routes are fixed constant slugs, not filesystem paths. The server refuses unrecognized Host headers, directory listings, file symlinks and traversal. Document text and known token patterns are redacted on a best-effort basis; curation is necessary. The page never evaluates source markup. This is a loopback-only tool, not a hardened multi-user service.

The roster is the last verified assignment snapshot, not a live worker meter. On each founder checkpoint, replace it with the current six seats and separate research, implementation, testing and review. Say which proof or decision each seat is handing to whom. Keep older milestones in the journal rather than mixing them into the current roster.

## Verify

Run `python3 -B -m unittest -v tests_board` and `node --check app.js`. HTTP tests use an ephemeral port and synthetic data; founder source files are not modified.

Optional real-browser check: `node tests_ui.mjs` uses installed Chrome/Chromium with a disposable isolated profile, ephemeral loopback server and synthetic fixtures. Set `CHROME_BIN` if Chrome is in a nonstandard location. This exercises filters, agent rosters, document reading, mobile width and error states.
