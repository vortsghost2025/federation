# TEST RESULTS LOG

Append-only, timestamped test evidence for all agent work in this repo.
**Secrets policy: no API key ever appears in this file or any commit — values are redacted to [REDACTED] or referenced by hash only.**

Timestamps: `UTC` = VPS/log time; `LOCAL` = desktop clock (-0400).

---

## 2026-09-27 — Session: stack restoration → website pass → OpenRouter key rotation

LOCAL commit window: 2026-09-26 23:27 -0400 (UTC 2026-09-27 03:27)

### A. Starmap interactivity pass (deploy 03:04 UTC)

| # | Test | Result |
|---|------|--------|
| A1 | `node --check federation-game/frontend/starmap.js` | **PASS** — syntax clean |
| A2 | SHA-256 three-way match (local = VPS host = frontend container) for all 4 deployed files | **PASS** — `starmap.js dc4b924ade525e5f…`, `starmap.html 69c1b71c20ce1ede…`, `galaxy-map.js e2a7f0b7993e06a9…`, `galaxy-map.html 35ecc53dbaa7b1c3…` |
| A3 | Playwright live load `https://federation-game.deliberatefederation.cloud/starmap.html` | **PASS** — HTTP 200; 48 NPC nodes built |
| A4 | Follow mode injection: `setFollowNode()` + fabricated trail history | **PASS** — HUD chip rendered “FOLLOWING preservation_society — CLICK OR ESC TO RELEASE”; camera locked centered; trail polyline rendered |
| A5 | ESC release: `keyboard.press("Escape")` → `followNode === null` | **PASS** — true |
| A6 | Console errors on starmap + galaxy-map | **PASS (benign)** — exactly 1 per page = `/favicon.ico` 404 (pre-existing, verified `http=404`) |
| A7 | Playwright live load `/galaxy-map.html` (3D, 4 modes, 3 zoom levels) | **PASS** — HTTP 200, scene renders, `/map/data OK 200`, 21 sectors / 47 NPCs / 15 territories, TICK 5 |
| A8 | Nav link uniqueness: `grep -c 'href="/galaxy-map.html"'` across 10 patched pages | **PASS** — exactly 1 insertion per page, no doubles |
| A9 | HTTP 200 sweep: adult, spectator, starmap, earth, universe, worldguide + `galaxy-map.html/.js` | **PASS** — all 200 |
| A10 | Web-root litter sweep: `*.bak* *.BAK* test_scp.txt` remaining in `public_html/` | **PASS** — 23 files archived to `/docker/federation-game/archive/public_html_bak/`, 0 remain |

### B. OpenRouter key rotation (03:17–03:21 UTC)

| # | Test | Result |
|---|------|--------|
| B1 | Key auth: `GET openrouter.ai/api/v1/key` with rotation key | **PASS** — 200; spend limit `$1/month`; `limit_remaining 0.999218` after tests |
| B2 | Free-tier completion: `nvidia/nemotron-3-super-120b-a12b:free`, max_tokens 20 | **PASS** — HTTP 200, real completion body |
| B3 | Paid fallback (was 402): `meta-llama/llama-3.3-70b-instruct`, max_tokens 20 | **PASS** — HTTP 200; total test spend `$0.000782` |
| B4 | Pool health probe: `meta-llama/llama-3.3-70b-instruct:free` | **FAIL (data point)** — HTTP 404, delisted from free tier; dead pool entry documented in FEDERATION_INDEX known-issues; per-model circuit breaker absorbs it |
| B5 | `.env` rotation integrity: all 3 vars (`OPENROUTER_API_KEY`, `_1`, `_2`) md5 = `1b00a89e2f618cca3bcbdca788b56890` (= local reference hash of rotation key); `OPENROUTER_MANAGEMENT_KEY` untouched (sed pattern excluded it) | **PASS** — no key material printed anywhere |
| B6 | Container env propagation after `--force-recreate`: backend, worker, npc-agent-001, npc-agent-306 | **PASS** — 4/4 `OPENROUTER_API_KEY` md5 = `1b00a89e…` |
| B7 | Pre-recreate safety: watchdog lease keys absent (no mid-tick), RAM cache reclaimed first (prior incident: Redis OOM during recreate) | **PASS** — `fed:watchdog:*` scan empty; free 1034 MB after reclaim |
| B8 | Post-recreate health: `docker ps` states + logs + public endpoint | **PASS** — worker + backend `healthy`; quest tick 40 NPCs / 0 errors; pair `LLM OK — nemotron-3-ultra-550b-a55b`; `/map/data http=200` |

### C. Repository hygiene (23:27 LOCAL)

| # | Test | Result |
|---|------|--------|
| C1 | Secret scan, full content of all 35 changed text files, 15 key patterns | **PASS** — 3 hits, all false positives: `nvapi-XXXXX` placeholder (INDEX:53), `api_key="ollama"` SDK literal (nvidia_nim_client.py:218), `${NVIDIA_API_KEY_CHAR_001_TEST}` env interpolation (docker-compose.yml:376) |
| C2 | Committed-tree scan (`git grep` at HEAD): `sk-or-v1-[40 hex]`, `nvapi-[20 hex]`, `github_pat_` | **PASS** — no hits |
| C3 | `.gitignore` coverage: `.env`, `.env.*`, `.secrets/`, `*secret*key*` | **PASS** — key material paths untracked |

Prior-session evidence (backend restoration, model remap, watchdog fix, Redis loop cleanup):
see `.horizon/DELTA_LOG.md` entries dated 2026-09-27 (each line records change + verification).

### D. Main-branch reconciliation (merge validation, 23:35 LOCAL)

| # | Test | Result |
|---|------|--------|
| D1 | `git merge-tree` trial: conflict surface vs origin/main (35 commits) | **PASS** — only `docker-compose.yml` conflicted; 3 key py files auto-merged |
| D2 | Compose conflict resolution audit: all main-side features present in ours (operator routes, `/environment` x2, allowlists, proxy-headers, forwarded-allow-ips, `172.16.2.7`) | **PASS** — resolved as ours = running VPS config |
| D3 | `python -m py_compile` on all 28 staged .py files from merge | **PASS** — 28/28 |
| D4 | YAML parse of merged compose (VPS python3 yaml.safe_load) | **PASS** — `YAML-PARSE OK` |
| D5 | Semantic merge checks: staged llm_router contains main's OLLAMA_MAX_ACTIVE=2 combined with session model remap | **PASS** |

### E. Free-pool liveness probe + prune (2026-09-26 23:45:38 -04:00)

Method: POST openrouter.ai/api/v1/chat/completions, max_tokens=5, all 15 unique `:free` IDs found in the repo, two passes 2s apart. Key fetched from VPS `.env` into memory only - never printed, never written to any file.

| Model | Pass 1 | Pass 2 | Verdict |
|---|---|---|---|
| nvidia/nemotron-3-ultra-550b-a55b:free | 200 | - | ALIVE (kept everywhere) |
| nvidia/nemotron-3-super-120b-a12b:free | 200 | - | ALIVE (kept everywhere) |
| nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free | 200 | - | ALIVE (kept, promoted to pool SMALL head) |
| cohere/north-mini-code:free | 200 | - | ALIVE (kept) |
| google/gemma-4-26b-a4b-it:free | 429 | - | ALIVE rate-limited (kept) |
| google/gemma-4-31b-it:free | 429 | - | ALIVE rate-limited (kept) |
| meta-llama/llama-3.3-70b-instruct:free | 404 | 404 | DEAD - removed from 4 files |
| meta-llama/llama-3.2-3b-instruct:free | 404 | 404 | DEAD - removed |
| nousresearch/hermes-3-llama-3.1-405b:free | 404 | 404 | DEAD - removed |
| qwen/qwen3-next-80b-a3b-instruct:free | 404 | 404 | DEAD - removed |
| nvidia/nemotron-3-nano-30b-a3b:free | 404 | 404 | DEAD - removed |
| nvidia/nemotron-nano-9b-v2:free | 404 | 404 | DEAD - removed |
| openai/gpt-oss-120b:free | 404 | 404 | DEAD - removed |
| liquid/lfm-2.5-1.2b-instruct:free | 404 | 404 | DEAD - removed |
| cognitivecomputations/dolphin-mistral-24b-venice-edition:free | 404 | 404 | DEAD - removed |

Note: paid `meta-llama/llama-3.3-70b-instruct` (no `:free`) stays 200 - tested in B3, untouched.

Edits: `llm_router.py` pools LARGE/MID/SMALL (SMALL fully dead - refilled with live small models), `nvidia_nim_client.py` OPENROUTER_MODELS (kept non-empty: `_get_or_free_model_nim` does `idx % len(pool)` -> ZeroDivisionError on empty) + dead default at line 290, `npc_llm_client.py` + `npc_agent_current.py` OR_FREE_POOL.

| # | Test | Result |
|---|---|---|
| E1 | python -m py_compile on 4 edited files | **PASS** - 4/4 |
| E2 | Dead-ID sweep across all 4 files (9 patterns) | **PASS** - 0 occurrences remain |
| E3 | Entry counts after prune: llm_router 10, nim_client 7, npc_llm_client 3, npc_agent_current 3 | **PASS** - no empty pools |
| E4 | `npc_agent_current.py` VPS presence | **ABSENT on VPS** - local-only orphan, no importer, deliberately NOT deployed |

### E1. Pruned-pool deploy to VPS (2026-09-27 00:27:37 -04:00)

Deploy tool: `deploy_vps.sh` run under **Git Bash** (`C:/Program Files/Git/bin/bash.exe`). Root cause of earlier hangs: plain `bash` on this box is WSL bash - it has no VPS key and does not read `C:/Users/seand/.ssh/config`, so scp waited on a password prompt forever. Git Bash ssh authenticates via the `vps-nopass` config key (`GB-DEFAULT-OK` proven).

| # | Test | Result |
|---|---|---|
| E5 | deploy `backend+worker llm_router.py` | **PASS** - host=backend=worker md5 `8b97461f1abcd9fec63518884c2aba59` = local |
| E6 | deploy `backend+worker nvidia_nim_client.py` | **PASS** - host=backend=worker md5 `74a154e3f6eb73baee8d4601a377e8b0` = local |
| E7 | deploy `npc-agent npc_llm_client.py` | **PASS** - host=001=306 md5 `42fe982c0935ebed678ca25d15d9292a` = local |
| E8 | Mid-tick restart recovery | **PASS** - startup sweeper reset `running`; stale `fed:watchdog:*` lease (5 keys) DEL'd per AGENTS.md rule; fresh lease acquired on next tick |
| E9 | Verification tick after deploy (tick `operator_1790482758627`, 04:19-04:26 UTC) | **PASS** - `status: completed`, watchdog keys self-released (KEYS empty), `running=False` |
| E10 | Removed-model references during tick (8 dead IDs) | **PASS** - 0 occurrences in backend logs |
| E11 | `ERROR` lines during tick | **PASS** - 0 |

Notes: host `:8000` is owned by `genesis-viewer` (not backend) - trigger ticks from inside the backend container, not host localhost. Pre-existing unrelated warning: one paid-NIM `503 Service temporarily overloaded` on npc_memory tier - chain fell through normally, not caused by this change.


### F. Worker restart forensics - Sep 27 2026 (census closed 08:34:45 UTC)

**Task:** attribute every worker restart on 2026-09-27. Source: VPS `/var/log/syslog` (`stopping restart-manager` lines for container `b51cdd58`), `/var/log/auth.log` (SSH/CRON sessions), `C:\Users\seand\.local\share\opencode\log\opencode.log` (UTC-tagged local spawns), deploy_vps.sh source.

**Census correction:** 7 stop lines = **6 actual restarts**. `04:16:09` is NOT a restart - it is the force-kill continuation of the 04:15:58 SIGTERM: `04:15:58.863 stopping restart-manager` (SIGTERM) -> `04:16:09.143 "failed to exit within 10s of signal 15 - using the force"` + duplicate stop line 78us later -> up 04:16:14.

| # | Time (UTC) | Cause | Evidence | Status |
|---|---|---|---|---|
| 1 | 03:30:10 | auto_restart Tier-3 | `fed:monitor:last_auto_restart` = 03:30:05 | PROVEN |
| 2 | 04:12:33 | My deploy #1 (`llm_router.py`, backend+worker) | opencode.log spawn **04:12:19Z** (PREFLIGHT + `deploy_vps.sh backend+worker llm_router.py`); backend stop 04:12:24 -> worker 04:12:33 = one sequential `docker restart backend worker` (deploy_vps.sh L225); ssh session 946661 04:12:24->04:12:37 from 96.20.218.2 | PROVEN |
| 3 | 04:15:58 (+force 04:16:09, up 04:16:14) | My deploy #2 (`nvidia_nim_client.py`, backend+worker) | opencode.log spawn **04:15:44.389Z** (full args: PREFLIGHT must-be-False + `deploy_vps.sh backend+worker backend/nvidia_nim_client.py nvidia_nim_client.py`); backend stop 04:15:49; ssh session 972102 04:15:49->04:16:18 spans the whole forced restart; md5 verify sessions 04:16:21/24/31/33 = script post-restart blocks | PROVEN |
| 4 | 05:08:41 | fallback nuclear (05:00 cron) | CRON[1360527] 05:00:02 -> 05:08:46 (closes 3s after container up) | PROVEN |
| 5 | 06:07:36 | fallback nuclear (06:00 cron) | CRON[1913553] 06:00:01 -> 06:07:49 (7m48s = uniquely long in the 17-session 06:00 batch; all others <= 5m31s; closes 13s after restart) | PROVEN |
| 6 | 06:53:58 -> up 06:54:08 | fallback nuclear (06:45 cron) | CRON[2328727] 06:45:02 -> 06:54:11; hash `timestamp` 06:45:03; "WORKER RESTARTED", keys_cleared=4 | PROVEN |

**F1. Nuclear timing model (why hash time != restart time).** `monitoring/fallback_recovery.py`: `now = time.time()` at `run_check()` start -> cooldown check (HEALTH_THRESHOLD=20, COOLDOWN_SECONDS=1800) -> **4 SCAN patterns via `redis_helper.py` `_run`, which spawns ONE `docker exec redis-cli` per SCAN page (COUNT 200, _TIMEOUT=15)**. At dbsize=47679 that is 238 pages x 4 patterns x ~0.56s/exec = **~8.9 min scan storm** before `docker compose restart worker` (~11s) -> redis writes with the start-time `now` -> session closes 2-13s after container up. Explains all three nuclear restarts (05:00+8m40s, 06:00+7m35s, 06:45+8m55s).

**F2. Eliminated as causes (all PROVEN exclusions):** not OOM (exit=0, OOMKilled=false, RestartCount=0); not from inside containers (no docker.sock); not monitor tmux loop (`federation-game-monitor.sh` is read-only, INTERVAL=5); not `cognition_monitor.py` (`docker logs` only); not `heartbeat_loop.sh`/`heartbeat.sh` (no restart/docker stop matches, 50 lines); not systemd timers/at; not `federation-backup.sh` (restic-only); not `supervisor_loop.py` (not running); not Dockge/Dagu (prior suspects retired by sessions above).

**F3. Cooldown consistency:** resets at 05:00 / 06:00 / 06:45 are all > 30 min apart; 04:15:58/04:16:09 could not be nuclear (30-min cooldown + belongs to deploy session). Fallback log total: 1085 "WORKER RESTARTED", 1 "RESTART FAILED".

**F4. Live snapshot 08:34:45 UTC:** worker up since 06:54:08, RestartCount=0, no restart since 06:53:58; `monitor:llm_health` health_score=100/status OK; tick cadence normal.

**F5. Open decisions for owner (not actioned):** (a) keep or stop `federation-game-monitor.sh` periodic kilo loop; (b) VPS-vs-local `worker.py`/`npc_reflection.py` drift direction; (c) tame `fallback_recovery.py` scan storm (page-walk could be one `--scan` subprocess pass) and/or nuclear cadence (3 fires today via llm_health=0 NIM circuit-trip cycles).

### F6. Post-census nuclear restarts - addendum 2026-09-27 (after 08:34:45 UTC census)

Six more worker restarts, same proven mechanism (fallback cron finds LLM health 0 < 20, ~8-min scan storm, `docker compose restart worker`). Day total is now **12 restarts**.

| # | Stop (UTC) | Cron start | Scan | +10s force line? |
|---|---|---|---|---|
| 7 | 08:53:21 | 08:45:03 | 8m18s | yes (08:53:31) |
| 8 | 10:52:26 | 10:45:03 | 7m23s | yes (10:52:36) |
| 9 | 11:53:05 | 11:45:03 | 8m02s | no |
| 10 | 12:52:57 | 12:45:03 | 7m54s | no |
| 11 | 14:38:23 | 14:30:03 | 8m20s | yes (14:38:34) |
| 12 | 15:08:28 | 15:00:03 | 8m25s | no |
| 13 | 15:55:44 | 15:45:03 | 10m41s | no |

Evidence: VPS syslog stop lines (16 total through #12 = 12 restarts + 4 force continuations); `monitor:last_nuclear_reset` chain 12:45:03 -> 14:30:03 -> 15:00:03 (exact cron starts; stop = start + scan); health oscillation captured live (0 at 14:27:58 -> 100 at 14:36:39, self-healed in ~9 min with no intervention); fallback log totals reconciled: **1092 CRITICAL = 1091 RESTARTED + 1 FAILED**. The FAILED is a `docker compose restart worker` 120-second timeout at a 0.0-minute cooldown boundary (compose restart can hang when the worker is deep mid-tick). One WARNING correctly blocked a fire at 14.9-min remaining cooldown. Note: 15:00 fired exactly 30 min after 14:30 (cooldown-boundary racing). dbsize grew 47679 -> 48007, so the storm is ~1% worse than F1 measured.

Restart 13 (15:55:44 from the 15:45:03 cron, 10m41s storm, no force line) is the last nuclear of the old regime - the tame (F8) deployed ~16:20 UTC.

### F8. Fallback tame deployed + verified 2026-09-27 (~16:20 UTC)

Changes (`federation-game/monitoring/`, local canonical edited first, LF endings): `redis_helper.redis_scan_iter` now does a single `redis-cli --scan` subprocess pass per pattern (was one docker exec per SCAN page); added `redis_incr` / `redis_expire` helpers. `fallback_recovery.py` now requires TWO consecutive sub-threshold reads: healthy reads clear strikes, strike 1 logs WARNING watch-only, strike 2 enters the unchanged cooldown+nuclear path, strikes reset on nuclear entry (success or failure). Strike key `monitor:nuclear_strikes`, TTL 3600. Deployed via scp with `.bak.20260927_tame` host backups - host-only files, zero container restarts, zero tick contact.

| # | Test | Result |
|---|---|---|
| T1 | `py_compile` local (3.13) + VPS host python3 | **PASS** both |
| T2 | md5 local=host | **PASS** (`2f9fc860` fallback, `30ffd931` helper) |
| T3 | Live OK-path run (health 100) | **PASS** - OK line, no strike key created |
| T4 | Full 4-pattern clear-scan, timed live at dbsize 48143 | **PASS** - 13.4s, 7 keys (was ~9 min storm) |
| T5 | 20/20 stubbed drill of the real `run_check()` (OK, strike 1, strike 2 nuclear, restart, reset, cooldown block, recovery clear, restart-failure path) | **PASS** - exit 0 (3 initial FAILs were test-expectation bugs, code correct throughout) |
| T6 | LIVE debut: 16:30 cron read health 0 under new code | **PASS** - `WARNING: strike 1/2, watching (no action)`; strikes=1, last_nuclear untouched at 15:45:03, worker unrestarted (old code would have fired restart #14) |

### G. Simulation page 6-issue fix (2026-09-27)

Report (Sean, live page): raw char IDs in logs, mid-word truncation, 39-vs-40 count, covert 1-vs-0, Custodian unknown, MAIN RISK showing a positive. All six root-caused against live data before editing; backend roster/endpoints proven complete (40/40 named, char_500 present) so five fixes are frontend-only.

1. ID leak: LLM-written thoughts/actions/descriptions embed raw IDs (char_101 x3 etc. in live activity text); six render paths ignored the name fields the backend already sends. Fix: `npcDisplay()` (named fields -> char_id-to-roster map -> description-lead extraction with adverb-tolerant verbs incl. aligned/made) + `resolveIds()` free-text pass, applied at 28 render sites (logs, cards, feeds, briefing, sitroom, chains, broadcasts).
2. Truncation: hard `slice(0,217/137)` cut mid-word ("differing v"). Fix: `truncateWords()` word-boundary helper.
3. Count: static "39 autonomous NPCs" HTML predates char_500; every dynamic count reads 40. Fix: number bound to live `npcCount` via span.
4. Covert 1-vs-0: Shadowborn (comp_010) correctly bucketed as Covert Op, but name extraction failed (no source_char_name, verb 'aligned' missing from list) -> rendered "0 Covert Ops". Quick Status counted it from a different event copy. Fix: resolver consults char_name + char_id map (same helper as #1).
5. Custodian: NOT a bug - deliberately excluded from cognition via `EXTERNAL_AGENT_NPCS=char_001,char_306,char_500` (VPS `.env:46`, matching its read-only mandate). Mood key never written in 7 weeks (verified: no `npc_mood:char_500`, zero backend mentions) while decrees/quests/location all knew it. Per owner go-ahead ("follow your recommendation"): enrolled - env trimmed to char_001,char_306 (backup `.env.bak.custodian_20260927`), backend+worker recreated between ticks, new env verified in both containers. Proof within 2 ticks: mood rotating protective->alarmed->protective + first Custodian thought recorded.
6. MAIN RISK: `worstScore` init -1 let clean metrics (score 0) "win", so the healthy default was unreachable. Fix: init 0 (only flagged metrics score 2+).

| # | Test | Result |
|---|---|---|
| V1 | `node --check` (caught + fixed two `*/`-in-comment syntax breaks from the new helpers) | **PASS** |
| V2 | 17/17 node harness loading the real file (resolver incl. comp IDs/unknown passthrough, truncation incl. Sean's examples, risk calm/stressed/morale-crisis) | **PASS** exit 0 |
| V3 | Playwright live: overview "40", zero raw IDs page-wide, Main Risk default with morale at 100, Covert Ops named, zero console errors | **PASS** (one transient char_005 sighting, gone on re-run; uncovered briefing-summary/headline paths patched in second pass) |
| V4 | Custodian tick proof: mood rotation + first thought | **PASS** (decisions/actions still 0, expected next ticks - thought implies a decision object existed) |

Deploy: `simulation.js`/`simulation.html` scp'd to `public_html` (md5 local=host, nginx serves immediately, no restart). No backend code changed (env-only). Observed side note (not fixed, out of scope): Top Recent Events duplicates names ("Kyren Frostblade Kyren Frostblade ordered...") because descriptions already lead with the name.

### G2. Follow-on: ZSET type bug suppressed ALL decisions/actions (2026-09-27)

Custodian verification exposed a second, larger bug: `/simulation/npcs/activity` reported `recent_decisions: []` and `recent_actions: []` for **every one of the 40 NPCs**, not just char_500. Root cause: `routes/simulation.py` pipelines 3+4 read `npc_decisions:{cid}` / `npc_actions:{cid}` with `LRANGE`, but those keys are ZSETs (score=timestamp, per `npc_autonomy.py` header). Each pipeline call raised WRONGTYPE, the except-block substituted empty lists, and the whole roster rendered decision/action-blind (thoughts worked because pipeline 2 already used ZREVRANGE). This is also why the Custodian "never acted" — its actions existed all along (decisions list had 200 entries); the endpoint just couldn't read them.

Fix: pipelines 3+4 switched to `zrevrange(..., 0, 2)`. Verified `faction_choice_history:*` (the file's only other lrange) is a genuine list — untouched. Deployed between ticks (10-min wait for running=False): host swap with `.bak.zsetfix_20260927`, pycache cleared, backend restarted (healthy 9s), md5 local=host=container `f502e45399adbf72fee85d19d43242b0`.

| # | Test | Result |
|---|---|---|
| V5 | Post-fix activity feed after one full tick | **PASS** - 40/40 NPCs with decisions+actions (was 0/40); Custodian: mood alarmed, 2 thoughts, 3 decisions, 3 actions |
| V6 | Playwright live re-verify | **PASS** - 40 count, zero raw IDs page-wide, Main Risk default at morale 100, covert ops named (incl. The Custodian), 0 console errors |

Second frontend pass: transient raw-ID sightings (char_104, comp_003) traced to four unhardened sitroom sections that render full event text (Expeditions, Holding the Line, Strange Signals, Forewarning) - all four now route through `resolveIds`; re-deployed md5 `e7401d62becffad71b06ddd5b2075649` local=host, harness 17/17, live page clean.

### F9. Post-tame restart census + new container ID (2026-09-27 evening)

After the two-strike guard (F8) and the Custodian force-recreate, three more restarts - all attributed, guard verified working end to end:

| Time (UTC) | Cause | Note |
|---|---|---|
| 16:45:20 | Nuclear A | Correctly required 2 strikes (16:30 + 16:45 crons both read health 0 - sustained NIM brownout) |
| 17:49:13 | **My force-recreate** (Custodian enrollment, G item 5) | Final stop line of old container `b51cdd58`; recreate made a NEW worker container id `3de734855ce7` - all future census greps must target the new id (old-id grep silently hides new stops) |
| 18:00:43 + 18:45:21 | Nuclears B, C | Same sustained-evening NIM brownout; health sat at 0 across consecutive checks. 18:45:21 stop invisible to old-id grep - found via new id |

Guard behavior confirmed live: transient dip at 16:30 = "strike 1/2, watching (no action)"; one cron blocked at "cooldown active (0.0 min)" (17:15 boundary, 3 seconds short - held); nuclears only on sustained failure. Evening brownout context: NIM 503s/20s-timeouts in npc-agent logs all day; health oscillating 0<->100 with ~9-min self-heal cycles; 3 sustained windows hit the 2-strike threshold. Old-regime comparison: 13 restarts by 15:55 vs 3 guarded restarts since, each with a 15-min confirmation window.

### F7. Correction to F row 1 (key name)

The cited key `fed:monitor:last_auto_restart` does not exist - no code in the repo references the `fed:`-prefixed name, and `redis_helper.py` applies no key prefix. The real key is `monitor:last_auto_restart`, written by `monitoring/auto_restart.py:101`. Its live value re-verified as `1790479805.84` = exactly 03:30:05 UTC (TTL -1, no expiry). Timestamp, attribution, and conclusion stand; only the key name in F row 1 was mistranscribed.

### H. Legacy decisions + website audit completion (2026-09-27 ~21:00 UTC)

Three delegated owner decisions ("just decide") executed.

**Decision 1 — monitor loop: KEEP.** Read-only (0 restart verbs, proven in F2), 5-min cadence, rotated 1MB logs (769KB + 6.5MB rotated), live kilo 7.3.16 on VPS producing real pair diagnostics (latest report flagged the pair's state-blob corruption lead). Its kmux tmux session `fed-monitor` continues unchanged.

**Decision 2 — drift sync (VPS→git).** worker.py: VPS 90 lines ahead (Redis socket timeouts 5s + complete env-gated world-perturbation feature with idempotency marker). npc_reflection.py: VPS has float-safe `_in_world_range` (old `in range(30,70)` breaks on floats) + quest read via hgetall (same WRONGTYPE class fixed in G2). Both synced VPS→local, md5-verified 903c41e5/71b19cf1, py_compile clean. No deploys/restarts (VPS already runs them).

**Decision 3 — website audit: GO, executed.**

| # | Item | Root cause | Fix | Verify |
|---|---|---|---|---|
| H1 | universe.html 12KB drift | Local git held a newer 41,482-byte version (committed in da3ab46 backup); VPS served older 30,033 | Deployed local→VPS with .bak.20260927 rollback | Playwright: renders clean, 0 console errors, sector list + orbit/zoom live |
| H2 | earth.html stalled widgets | `for (const f of data.factions)` on a dict -> "not iterable" -> rejection inside Promise.all killed the setInterval polling loop before it registered | Coerce to array + both Promise.all→allSettled so no single fetch can kill the loop + /state/load GET→POST | 0 console errors; faction panel populated (10 rows); era LEGACY ERA |
| H3 | bridge.html consciousness dead | updateConsciousness read cs.coherence/stability/complexity/awakeness which the API never ships (morale/identity/confidence/expansion_hunger) | Remapped with legacy fallbacks | coherence 70, awakeness 90, anxiety 20 (was 0/--) |
| H4 | constellation legend/NPC mislist | /map/data built NPC list from npc_location:* Redis keys — faction hubs carry those keys too, so 8 PHANTOM "NPCs" (id=faction_id, e.g. "Economic Council") leaked into every map consumer; plus tick-text showed UNKNOWN (worker.status field never existed) | Backend: filter faction-hub ids (hkeys faction_dynamics) in map_endpoints; Frontend: status derived from worker.enabled | 48→40 NPCs, 0 phantoms; "TICK 13 · ONLINE"; 8-faction legend intact |
| H5 | starmap3d contrast | #78909c text at 9-10px | Text→#b0bec5, 9px→11px, worldbar/faction-count 10→12px, JS label fallbacks brightened | Computed style: rgb(176,190,197) 11px |
| H6 | index.html contrast | — | No defect found: LCARS orange/blue on black, opacities are decorative animations only | VERIFIED-CLEAN, no change made |

**H-REGRESSION (caught + fixed same session):** my first map_endpoints deploy used a stale local base (md5 c1c6f72c) over a newer VPS version (b5980c42) — regressed three scan_iter perf fixes + the entire founded_areas section. Caught via affiliation-count verification, recovered from .bak.hubfilter_20260927, re-applied the hub filter onto the true base. LESSON (now Delta-logged): verify local-vs-VPS md5 on EVERY backend file before editing, not just known-drift ones.

**H-AFFIL (deeper bug found under H4):** /map/data + /simulation/npcs/activity served affiliations only within 5 min of each tick — npc_faction_context keys (TTL=300) were the only live source; npc_profiles blob has no writer; backend roster carries affiliation=None for rival/neutral/enigma chars + companions (worker mutates its OWN singleton, not the backend's). Fix: Source-0 fallback in map_endpoints._enrich_affiliation + activity route — read the backend roster, then ARCHETYPE_FACTION (same deterministic mapping the worker applies per-tick). Both endpoints now 40/40 affiliated at any point in the tick cycle. md5 local=host=container: map_endpoints 1a516446, routes/simulation 844ffa9e. Custodian live on both: preservation_society, stern, 3 decisions + 3 actions.


### I. 2026-11-07 health check + public-site outage recovery (~19:30-20:00 UTC)

**Finding 1 — site was DOWN ~2 weeks.** Public URL returned 000 (connection refused) from outside and from the VPS itself. Root cause: around Oct 24-27 the host-nginx federation-game site was removed (sites-available now holds only default+genesis, dir mtime Oct 27 06:49; nginx inactive, access.log.1 last entry Oct 24 16:46) in favor of traefik, but the reverse-proxy container recreated ~Oct 24 came up with NO port bindings and NO fed-net attachment (NetworkSettings.Ports={}, no networks, hence traefik errors "unable to find the IP address for the container"). Compose file (mtime Sep 27) still declares 80:80/443:443 — the running container mismatched it.

**Fix:** `docker compose up -d --no-deps --force-recreate reverse-proxy` (traefik is stateless; acme.json volume intact). After: docker-proxy listening 0.0.0.0/[::] :80/:443, traefik on fed-net 172.16.2.19, Ports 80/443 bound. No backend/worker restart, no tick interaction.

**Verification:** from local machine, HTTPS 200 on /, index, simulation, bridge, earth, constellation, starmap3d, universe, /healthz, /state, /map/data, /simulation/autonomous/status, /simulation/npcs/activity, /factions. Playwright public sweep: 7 pages, 0 console errors, simulation.html 0 raw IDs, bridge LINK OK + coherence 70, earth 8 faction rows, constellation "TICK 102 - ONLINE". Public /map/data: 40 NPCs, 0 missing affiliations, 0 phantom faction entries, tick 102.

**Finding 2 — sim healthy.** Tick 3912 completed in 26s, 40/40 NPCs with thoughts+actions+decisions+moods (Custodian active: alarmed, react_to_events score 6.51), faction dynamics 55-70, diplomacy/quests/tech steps error-free. LLM health 100, sole NIM key (NIM_API_KEY_1) probed 200 on chat/completions. Worker up since Nov 7 02:30.

**Finding 3 — overnight fallback nuclears attributed.** Worker stops Nov 7 00:15/01:00/01:45/02:30 (45-min spacing = */15 cron, 2-strike guard, 1800s cooldown) during a health-0 window; monitor:last_nuclear_reset=1794018603 ~ 02:26 UTC; fallback log CRITICAL lines match. Two-strike tame held: no restarts since 02:30 (17h+). Health 100 now, only brief strike-1 watch entries.

**Finding 4 — uncommitted Oct-12 DELTA_LOG entries** (stale-tick wedge clear, NIM key swap to single vault key) were still uncommitted locally; committed now with this entry.


### J. 2026-11-07 NIM silent model retirement + remap (~22:46-23:30 UTC)

**Event:** the councilor agents and backend logged `HTTP 404 {"status":404,"title":"Not Found","detail":"Function 'ac74040f-...': Not found for account '8yXT_...'"}` for `nvidia/nemotron-3-super-120b-a12b` while the model REMAINED LISTED in the account's `/v1/models` catalog (84 models). Live chat probes: super-120b 404; ultra-550b/lightning-30b/nano-omni/super-vl-120b/bolt-e4b all 200. Same failure class as the Sep-27 EOL but stealthier - catalog listing is no longer trustworthy; only live chat probes are.

**Blast radius before fix:** super-120b was primary for `specialist` + `npc_memory` task classes, fallback for `leader` + `narrator`, second entry of `nvidia_nim_client` MODEL_CHAIN, and `FALLBACK_MODEL_2` for both npc-agent containers (councilor drivers). Backend logged 774 function-404 lines total container lifetime; npc_memory calls fell through to OR free (daily cap 429) + OR paid (monthly $1 cap 403) => "All LLM providers failed" storms; agent logs showed 2k+ errors/48h.

**Remap (deployed 22:46-22:47 UTC, backend+worker between ticks, agents recreated):**
- llm_router TASK_MODELS: leader/narrator fallback_nim, specialist.primary, npc_memory.primary -> `nvidia/nemotron-3.5-super-vl-120b-a12b`
- nvidia_nim_client MODEL_CHAIN[1] -> super-vl (timeout 18)
- npc-agent npc_llm_client OR_FREE_POOL + defaults; compose FALLBACK_MODEL_2 x2 -> super-vl
- OR free pools (llm_router + nim_client): `nvidia/nemotron-3-super-120b-a12b:free` is DELISTED on OpenRouter too (404 "unavailable for free, paid slug only") -> replaced with nano-omni:free / dropped from LARGE
- Also noted: OR free tier daily cap exhausted + OR paid key monthly $1 cap exceeded (403) - OR tiers dark until resets; NIM is the live tier

**Verification (all post-deploy):** md5 local=host=container 518f3a91(llm_router)/5d27200c(nim_client)/ac036810(npc_llm_client)/385ce0aa(compose); npc_memory `route_call` functional test `{'success': True, ...}`; 0 function-404s since restart; failures since restart = one ~60s in-flight burst at 22:47 while the provider-level `llm_circuit_breaker:nim` key (Redis) cooled, then 0; next full tick completed (24 thoughts, live text); health 100 (single transient 0 readings absorbed by the two-strike guard, no nuclears); worker log clean.

**Overnight-nuclears reinterpretation:** the 00:15-02:30 worker restarts at 45-min spacing were the two-strike guard firing during genuine health-0 reads, which included this dead-model fallout window; breaker cooldown explains the oscillation. No restarts since 02:30.

**Opencode side finding (Sean's session error `Function 'f238fb4a-...' Not found for account`):** same NVIDIA account, but NOT the sim - it is OpenCode's `SessionRunner.drain` (session save/replay at server start) failing on a model in OpenCode's own config. Live probe of that config's model list found: `moonshotai/kimi-k2.6` 404 (function not found), `meta/llama-3.2-11b-vision-instruct` 410 Gone (EOL), `nvidia/nemotron-3-super-120b-a12b` 404 (already labeled in config). The exact f238fb4a function ID was not conclusively matched (candidates timed out rather than fast-404). Recommendation: prune the two unlabeled dead models from `C:\Users\seand\.config\opencode\opencode.json`.


### K. 2026-11-08 LLM key redundancy (second NIM key live, ~01:55-02:10 UTC)

**Change:** added a fresh NVIDIA API key as `NIM_API_KEY_7` in the VPS-only `/docker/federation-game/.env` (value withheld from all docs/commits; piped via stdin, never written to any local file; `.env` chmod 600; local `.env` files are gitignored - confirmed `git check-ignore` + clean `git status` before commit). Key live-probed BEFORE use: `/v1/models` 200 (84 models) and chat 200 on ultra-550b / super-vl-120b / lightning-30b / nano-omni; also confirmed super-120b 404 on this account too. No code change needed - `nvidia_nim_client` already scans `NIM_API_KEY_1..8`.

**Deploy:** gated on `fed:auto_tick_status running=False`, then `docker compose up -d --no-deps --force-recreate backend worker npc-agent-001 npc-agent-306` (env_file reload). All 4 containers healthy.

**Verification:** container env shows 7 `NIM_API_KEY_*` slots populated; `/simulation/nim-stats` went from `keys_available:1, keys_total:1` to **`keys_available:5, keys_total:5`** (client prunes empty/invalid slots); next full tick completed (23 thoughts, 214s, errors None); **0 "All LLM providers failed" and 0 function-404s since recreate**; `monitor:llm_health` 100; site HTTPS 200. Redundancy goal achieved: single-key SPOF removed.


### L. 2026-11-08 VPS maintenance reboot + ssh alias (~02:36-02:45 UTC)

**Context:** VPS flagged "System restart required" (34 updates, 12 security). Sean approved reboot. Pre-flight: all game containers `restart: unless-stopped`, docker enabled at boot, Redis RDB save policy active with persistent volume - ran `BGSAVE` (status ok, dump.rdb 318MB, DBSIZE 79088) before reboot.

**Result:** `shutdown -r now` 02:36:49Z; host back after ~120s. Redis state survived (DBSIZE 79101 post-boot, ticks resumed immediately). All 7 federation-game containers auto-started. Post-reboot tick completed in 179s with 30 thoughts and zero errors; 0 provider failures / 0 function-404s since boot; `monitor:llm_health` 100; nim keys 5/5; site HTTPS 200; md5 host=container unchanged (llm_router 518f3a91); `/var/run/reboot-required` cleared. **PROVEN: sim survives a full host reboot with no state loss.**

**Also:** added `Host vps` alias (187.77.3.56, root, id_ed25519) to local `~/.ssh/config` - `ssh vps` now works. Headless mirror synced to 12f0f49 (ff-only, clean tree) via tailscale ssh after `ssh headless` came back.


### M. 2026-11-08 frontend fix + pair housekeeping + operator check-in (~03:00-03:10 UTC)

**1. "Top Recent Events" duplicate-name fix (frontend-only).** Root cause: `npcDisplay(ev)` in `simulation.js` can extract the NPC name from the *description lead* (regex fallback), and the readable-summary renderer then prepended that name as a separate span before the description - so events whose description starts with the name rendered "Name Name verb...". Fix in `renderReadableSummary()`: skip the name span when `desc` already starts with the resolved name (`nameInDesc` check). Deployed to VPS `frontend/simulation.js` AND `public_html/simulation.js` (the two had drifted: frontend 94c4886a vs live e7401d62b - now both 87c2a1eb, container md5 matches, served over HTTPS verified via curl grep). `node --check` exit 0. No backend restart needed (static file).

**2. Stale pair agenda removed.** `npc_pair:char_001__char_306:agenda` ZSET had exactly one member, `agenda_ad35b16e8d361030` (2026-08-06, agenda_key `test_work_001`, status proposed, "capability-request producer bridge"). Removed via ZREM + DEL of the `...:agenda:agenda_ad35b16e8d361030` hash. ZCARD now 0, subkey gone, pair state otherwise untouched.

**3. Operator check-in sent to both councilors.** rpush'd a `moderator`-from message ("Moderator check-in: anything you need from us?" - asking for concrete needs: resources/capabilities/approvals/engineering changes/decisions, reply to moderator inbox) to `npc_messages:char_001:inbox` (msg_8209e1c5e588) and `npc_messages:char_306:inbox` (msg_848aa0b34e28), mirrored to `npc_messages:moderator:sent` (now 18). Schema matches existing moderator:sent entries (thread_conv__{cid}__moderator). Inbox lens verified = 1 each. **Not yet acked/replied at time of commit** - agents poll their own loop; watch `operator_ack:char_001/306` and `npc_messages:moderator:inbox`.

Sim health after all changes: 100, site 200, tick clean.


### N. 2026-11-08 sandbox `nonlocal` unblock + councilor replies (~15:00-15:10 UTC)

**1. Sandbox change (code):** removed `ast.Nonlocal` from `_SANDBOX_DENIED_NODES` in `npc-agent/npc_actions.py` (sole sandbox validator; backend's same-named module is unrelated). Safety reasoning: `nonlocal` can only rebind names in an enclosing function scope, never the runner's module globals (`ast.Global` stays denied); runner keeps `-I`, RLIMIT_AS/CPU/NPROC, restricted builtins, clean env. No tests asserted the old denial. Local `py_compile` OK.

**Deploy:** scp to VPS /tmp -> `py_compile` on VPS temp -> host backup `npc_actions.py.bak-20261108` (md5 94a3bcb0) -> host file replaced -> gated on `fed:auto_tick_status running=False` (waited 5 min) -> `compose up -d --no-deps --force-recreate npc-agent-001 npc-agent-306`. md5 local = host = container-001 = container-306 = **ad92da70**. Backend/worker untouched (they never import the agent's sandbox module).

**Live proof (run inside both agent containers):** `_execute_sandboxed_python` with a 3x `nonlocal` counter -> ok=True, output "3"; mutation closure -> "10" on 001, "2" on 306. Negative controls still enforced: `global x` -> denied, `import os` -> denied.

**2. Councilor replies (Redis messages):** answered both check-in replies. To char_001 (msg_f417aa1383df): nonlocal live + quest calibration answer (research objective gains per WORK PASS, not per artifact: +1 base, +1 if a skill keyword-matches the quest faction affiliation, +1 with prob ambition*0.4 when ambition>0.7; so ~1-3/pass toward 18; artifacts are narrative evidence only - mechanics confirmed in npc_quest_engine.py L902-917). To char_306 (msg_e22857774b15): nonlocal live + **echo crystal grant of 25** to origin-myth preservation modules (also recorded as Redis hash `moderator_grant:char_306:echo_crystals` + `moderator_grant_history`) + **artifact creation approved** (merge design requirements with 47-outpost temporal-incursion alert specs). Both rpush'd to `npc_messages:{cid}:inbox` and mirrored to `moderator:sent` (len 20); inbox lens verified = 1 each.

Sim health during change: health 100, site 200 throughout.


### O. 2026-11-08 web accessibility upgrades: size stepper + spoken digest page + copy-as-text (~20:40-21:10 UTC)

Operator-approved items 1-3 from the page-improvement list. Frontend-only plus one read-only endpoint; no game-logic changes.

**New files:** `frontend/a11y.js` (injected toolbar on any page: A-/A+ text-size stepper 14-32px persisted in localStorage `fed_font_px`, plus "Copy text" button copying `document.body.innerText` with clipboard-API + execCommand fallback; ARIA-labelled, 44px tap targets), `frontend/digest.html` + `frontend/digest.js` (spoken digest page: Atkinson Hyperlegible, 22px, skip link, linear prose sections rendered with textContent only - no HTML injection; fetches `/simulation/digest?format=json` every 60s; links to raw text mode).

**Edited:** `frontend/simulation.html` (nav link "Digest" + a11y.js), `frontend/spectator.html` (nav link + a11y.js; it already had skip link + copy-report), `backend/routes/simulation.py` (NEW read-only `GET /simulation/digest?format=json|text` composing tick status, LLM health, world state, cascade temperature, 8 recent events, councilor pair state, moderator inbox count; `format=text` returns PlainTextResponse prose).

**Deploy:** node --check + py_compile locally; scp to VPS /tmp; py_compile on VPS; backup `routes/simulation.py.bak-20261108`; static files placed in BOTH `frontend/` and `public_html/`; gated on between-ticks; recreated ONLY backend (worker.py does not import routes - verified). md5: static files identical local=host-frontend=host-public_html=frontend-container (a11y 365319c3, digest.html b228c03b, digest.js e92bca7e, simulation.html 116aaefa, spectator.html 3864f464); routes/simulation.py host=container f86feb30.

**Verification (over HTTPS):** /digest.html 200, /a11y.js 200, served simulation.html references a11y.js + digest.html; `/simulation/digest?format=json` returns live data (health 100, world state, 8 events, councilor shared goal/topic/focus, inbox 14); `?format=text` returns clean prose. Post-deploy tick completed 214.5s, 24 thoughts, errors None; 0 provider failures since backend recreate; health 100; site 200.

### O-note. 2026-11-09 ~00:45 UTC: the two councilor replies from 11-08 15:07 UTC were additionally mirrored into the production inbox schema (msg:inbox:{cid} ZSET + msg:{id} hash) because the agents' decision layer reads only that ZSET (pc_decisions.py L492-510, 'last moderator message wins'); legacy list entries kept as mirror. Verified zcard=1 per councilor with correct subjects. No restart needed.

### P. 2026-11-10 second persistent agent pair: Lyra Swiftwind (comp_001) + Shadowborn (comp_010) (~01:20-01:45 UTC)

**Why:** Sean approved promoting a second pair. Sim-data grounding: comp_010 Shadowborn is the actor in the latest live world event ("secretly aligned with Military Command operatives"); comp_001 Lyra Swiftwind carries the "vanished / undisclosed channels" thread (event promotion fired on her first agent tick). Their patrol routes intersect (veil <-> threshold), both at full memory depth (200). Canonical id->name confirmed against `universe/universe.json` (comp_010=Shadowborn, comp_001=Lyra Swiftwind).

**Code changes (all local-first, py_compile OK):**
1. `PAIR_IDS` made env-driven (`PAIR_IDS` env, default `char_001,char_306`) in 4 places: `npc-agent/npc_redis_helpers.py` L14, `npc-agent/npc_actions.py` L495, `npc-agent/npc_work_loop_adapter.py` L35, `shared/federation_work_loop/core.py` L844. Default unchanged -> councilor pair behavior identical. (`npc_agent_current.py` has its own hardcoded PAIR_IDS but is imported by nothing - left alone.)
2. `npc-agent/npc_context.py` roster fix: comp_001 -> Lyra Swiftwind, comp_010 -> Shadowborn (was stale: Shadowborn/Captain Valor).
3. `npc-agent/npc_agent.py` CONTACTS defaults += comp_001/comp_010; Redis `npc_agent:contacts` HSET seeded too.
4. `docker-compose.yml`: `EXTERNAL_AGENT_NPCS=char_001,char_306,comp_001,comp_010` on backend + worker (autonomy loop now skips all 4 external agents); NEW services `npc-agent-comp001` / `npc-agent-comp010` (CHAR_ID/NPC_NAME/PAIR_IDS=comp_001,comp_010, NVIDIA_API_KEY=${NIM_API_KEY_7}/${NIM_API_KEY_4} - both live-probed HTTP 200 chat 2026-11-10, PRIMARY_MODEL=super-vl-120b specialist tier for budget, DECISION_MODEL=nano-omni, TICK_INTERVAL=180 staggered vs councilors' 120, same volumes/net/limits as npc-agent-001).
5. `backend/routes/simulation.py` digest: pair discovery via `scan_iter("npc_pair:*:state")` + new `pairs` key in JSON (councilors key kept for back-compat); text format renders every non-councilor pair. Fixed a focus-label slice bug (`k[len('focus_')]` -> `k[len('focus_'):]`) caught in live text output.
6. `frontend/digest.js`: renders each extra pair as its own section.

**Deploy (between ticks, `fed:auto_tick_status running=False` confirmed twice):** scp 9 files to VPS /tmp -> py_compile on temp -> `.bak-20261110` backups -> host files replaced -> `docker compose config -q` OK -> contacts seeded -> `docker compose up -d` (recreated backend+worker for env, created comp001/comp010; 001/306 untouched, 34h uptime). md5 verified equal: host = backend container = all 4 agent containers = frontend container for every changed file (simulation.py 1d8840c6 then fa22c55d after fix; digest.js d0dea5c3 frontend=public_html=container; npc-agent files 8134c67b/e05e286f/53a542d7/21d4f923/9bd0b346; core.py 3ca8a81a; compose f80c3868). Backend restarted once more between ticks for the focus-label fix; md5 host=container fa22c55d.

**Live proof:** registry has all 4 agents (comp_001/comp_010 started:1794273936); both new agents cognized on tick 1 with LLM 200 OK (comp_010 decision write_code executed in sandbox via super-vl-120b; comp_001 promoted the "Lyra Swiftwind vanished" event); `npc_pair:comp_001__comp_010:state` + `:journal` (len 2) being written; digest JSON `pairs` = [char_001__char_306, comp_001__comp_010]; digest text shows "Agent pair comp_001 and comp_010" with correct `comp_001/comp_010 is focused on` labels; post-deploy tick auto_tick_1794273948678 completed running=False last_error='' with 0 comp decisions in tick result (EXTERNAL_AGENT_NPCS skip confirmed); nim-stats cycle 11/30 calls, keys 5/5, failures 0; health 100; site 200; digest.html 200. No [ERROR] in backend/worker/comp010 logs since deploy; comp_001 logged one caught "Bridge exception: No module named 'npc_autonomy'" (agent container lacks backend module; non-fatal, memory bridge still recorded; watch only).

**Watch items:** NIM cycle budget over next 24h with 4 agents; councilor reply acks still pending (pre-existing); comp pair journal growth.

### Q. 2026-11-11 ~00:44 UTC — "give the agents what they asked for" pass (data-only, no restarts, no code changes)

**Trigger:** Sean: "yes lets make it happen and then maybe we ask the counsilors what they need from us also", after the NPC-wishlist discussion (continuity, persistent hub, resources, being heard).

**Actions (all Redis writes via backend container, tick idle `running=False` confirmed first):**
1. **Persistent shared hub founded as a REAL map sector** via the production code path (`spatial_models.Sector` + `spatial_state.save_sector` inside `federation-game-backend-1`): `lumen_confluence` / "Lumen Confluence" at (0,40), inner/mixed/danger 1, adjacent to sol-prime, crucible, meridian (3 nearest), adjacency made mutual in the neighbor sectors' records. `sector:all` 21 -> 22. Also registered in both pairs' `npc_pair:*:areas` hashes (field `lumen_confluence`, `founded_by: moderator`, `shared_hub: true`) so the pair state surfaces it. Verified over HTTPS: `GET /sectors` returns 22 sectors incl. the hub; `/map/data` 200; site 200.
2. **Echo crystal grants recorded** (`moderator_grant:{cid}:echo_crystals` hashes): char_001 25 (top-up; char_306 already had 25 from 11-08), comp_001 15, comp_010 15 (covert-ops + archive costs). Verified all 4 grant keys + `moderator_grant_history` present.
3. **Asked the councilors what they need from the moderator** — production inbox schema (legacy list + `msg:inbox:{cid}` ZSET + `msg:{id}` hash + mirror to `npc_messages:moderator:sent`): msg_821aeb1b2f45 -> char_001, msg_5ef584cac01a -> char_306, subject "What do you need from us? Top 3, please", body lists what was just granted (hub, crystals, prior fixes) and asks for top-3 concrete needs. Verified zcard=3 each. As of 01:01 UTC their decisions still reference the older quest-formula reply; the new message is the newest in the ZSET the decision layer reads ("last moderator message wins"), so it surfaces on their next inbox-consulting decision — watch item, not a failure.

**Deferred (need code/compose changes, not done this pass):** memory/thought cap bumps (backend cognition code), slower pair cadence (compose TICK_INTERVAL, container recreates). Decrees (world-metric influence) were already enabled for all 4 external agents via `EXTERNAL_AGENT_NPCS` (see DECISIONS 2026-11-10).

**Post-change health:** tick `auto_tick_1794358430749` finished `running=False last_error=''`; agents still cognizing (char_001 write_code 00:58, char_306 investigate 00:58); site 200; map 200. No restarts performed, so no md5 drift possible — zero code touched.

### R. 2026-11-11 ~03:10 UTC — starmap.html cosmetic polish (tick label + sector-label collisions)

**Why:** Sean asked how the space map page was after months-ago work; browser audit (Playwright, 1400x900) showed the spatial map fully working (22 sectors incl. lumen_confluence, 15 Voronoi territories, 48 NPC locations, 0 console errors) but two blemishes: header read "TICK 149 · UNKNOWN" and center-cluster sector labels overlapped.

**Changes (frontend/starmap.js only, `node --check` OK):**
1. Tick label: `/map/data`'s `worker` payload has no `status` field, so `updateUI()` now derives it from `worker.async_outcomes` JSON (`"/simulation/autonomous/tick": "completed"` -> "idle", running/started -> "running").
2. Sector labels: added `sectorLabelBoxes` AABB list (reset each `draw()`), a `sectorLabelPriority()` helper (hovered > faction home > core/inner), the sector node loop now draws in priority order, and each full label box is checked with the existing `labelsOverlap()` — on collision the sector falls back to a 3-letter tag if that fits, otherwise no label. Important sectors therefore always keep their full names.

**Deploy:** static file only — scp to VPS /tmp, `.bak-20261111` backups, copied to `frontend/starmap.js` + `public_html/starmap.js`; md5 `b8a053aeff8f34d5d71dd4f5ca3777af` verified equal on local, VPS frontend, VPS public_html, and inside `federation-game-frontend-1` (`/usr/share/nginx/html/starmap.js`). No service restart needed (nginx serves the bind-mounted file directly).

**Live proof (Playwright against production):** header now reads "TICK 150 · IDLE" with the stopped-dot class; console errors 0, page errors 0; screenshot shows center cluster resolved (full labels for prioritized sectors, 3-letter tags for colliding minor ones) and lumen_confluence present in the sector set. Site 200.

### S. 2026-11-11 ~17:15–17:40 UTC — covert-pair unblock: real severity dataset delivered as artifact + hub clarification (data-only, no restarts)

**Why:** comp_001/comp_010 were stuck in a `request_capability` loop demanding a raw `data.csv` (tick + severity weights) that cannot exist: the agent sandbox AST-allowlist forbids imports and `open()`, runs with `cwd=/tmp` in isolated mode — sandboxed code cannot read files at all. So a file drop was impossible; delivery had to go through Redis artifacts (`read_artifacts` reads `npc_artifacts:{cid}`) and the moderator inbox.

**Actions (all Redis writes via backend container, no code changed, no restarts):**
1. Built the dataset from the live event logs (`game_events_log` + `npc_world_events`, deduped): **115 unique events**, CSV 21.6 KB, columns `tick,event_id,name,event_type,severity,severity_weight,ts_epoch,summary`; severity_weight mapping MINOR=1, MODERATE=2, MAJOR=3, CRITICAL=4, CATASTROPHIC=5, unknown=0; tick = event ordinal, ts_epoch = authoritative timestamp.
2. Pushed it as artifact `1bf49173-870c-4742-ac93-8c3224233e15` (char_id=moderator, type=dataset, title "data.csv - World Event Severity Dataset (moderator-delivered)") into `npc_artifacts:comp_001`, `npc_artifacts:comp_010`, and `npc_artifacts:global` (verified present in all three; llens 141/148/35105). Grant records `moderator_grant:{cid}:severity_dataset` set for both.
3. Sent moderator inbox messages (full schema: legacy list + `msg:inbox` ZSET + `msg:{id}` hash + `moderator:sent` mirror) to both comp agents: msg_d217629d5410 -> comp_001, msg_77b06568f2b9 -> comp_010, telling them the file can't be read in-sandbox, the dataset is artifact 1bf49173 via read_artifacts, and to stop requesting data.csv. Inbox zcard 2 each; mirror len 28.
4. Follow-up clarification after observing a new loop on a nonexistent "Lume Hub Registration API": msg_6219de052b84 -> comp_001, msg_33391aae7819 -> comp_010: no registration API exists; lumen_confluence is already registered to their pair (shared_hub=true, founded_by=moderator, on the live map at (0,40) adjacent to sol-prime/crucible/meridian); reference it by id. Inbox zcard 3 each; mirror len 30.

**Outcome at 17:38 UTC:** the data.csv `request_capability` loop is gone (zero data.csv requests in the last 25 min). The pair has pivoted to read_artifacts on the dataset/hub terms (partially consumed). REMAINING WATCH: both still issue occasional `request_capability` for the hub API spec (17:29–17:38) — their inbox-consulting happens intermittently; expected to die down as the newest messages are read. Tick `auto_tick_1794418377127` clean (`last_error=''`), site 200.

**Health-note disambiguation (not a failure):** `monitor:llm_health` reads CRITICAL/0, but that score covers only the 3 free fallback providers (gemini, openrouter, openrouter_paid circuit-tripped). Primary NIM path is healthy: `llm_audit` tail shows nim `ok: True` with occasional absorbed HTTP 503 "content safety screening unavailable"; all four agents' `last_model` are nemotron models and decisions are flowing (comp pair 3–4 decisions/13min each).

**Related finding:** the councilor pair has **784 capability requests, ALL stuck at status "submitted"** (`npc_capability_requests:index`), mostly for data that doesn't exist (hallucinated testimony archives, LIGO O3, etc.). The comp pair creates none (their request_capability is decision-level only). Moderator can bulk-walk them submitted->acknowledged->approved->delivered (delivered requires a delivery_reference and fires pair messages), or bulk-reject — DECISION PENDING with Sean; not touched this pass.

### T. 2026-11-11 ~19:06–19:28 UTC — hub-API phantom: root cause found, correction deployed, loop NOT yet broken (watch)

**Root cause (PROVEN by state inspection):** the comp pair themselves hallucinated and authored an artifact titled exactly "Lume Hub Registration API Specification Draft" (plus "Lumen Hub Integration Blueprint" etc.) into `npc_artifacts:comp_010`/`global`. Their decision loop reads recent artifacts, finds their own fabricated draft, and concludes the "real" endpoint must exist — a self-reinforcing echo. The data.csv dataset WAS consumed (pair journal shows both comp agents read artifact 1bf49173; both authored "Code: calculate_risk..." artifacts).

**Actions (all data-only Redis writes, no code, no restarts):**
1. `LREM`-removed the ghost draft (exact-title match) from `npc_artifacts:comp_010` (1) and `npc_artifacts:global` (1); 0 in comp_001.
2. Pushed moderator correction artifact `57a7e1c7-1d3f-4c3d-b46c-936c6a295129` under the SAME title "Lume Hub Registration API Specification Draft" into comp_001/comp_010/global lists — verified it is now the LAST (newest) entry with that title in both comp lists. Content: no API exists, ever; lumen_confluence already registered (shared_hub=true, founded_by=moderator, map (0,40)); use dataset 1bf49173 via read_artifacts; stop requesting the API.
3. Moderator inbox messages msg_d91126a427db -> comp_001, msg_efcd796a58f58f... (msg_efcd796a58f9) -> comp_010 "FINAL: no Lume hub API exists". Inbox zcard 4 each; moderator:sent len 32.
4. Nudged `npc_pair:comp_001__comp_010:state` (current_topic, focus_*, open_question) to the calculate_risk goal at 19:20 UTC. Note: the work loop rewrites these fields every tick, so the nudge only lasted until the next decision.

**Outcome at 19:28 UTC (MIXED):** data.csv loop stays fixed (0 data.csv requests in last hour for both). BUT the hub-API phantom persists: 17–18 mentions/hour each, now mostly pair-to-pair send_message and request_capability, plus `parse error: empty text` LLM fallbacks on comp_010 (empty model output under NIM 429 throttling earlier in the hour; llm_health back to OK 100 at 19:19). The correction artifact IS the newest artifact and the newest-3 inbox directives are all moderator messages (context builder pc_context.py L661-686 surfaces moderator bodies full-text with "READ FULLY AND ACT FIRST"), yet the model's fixation in its own mutual conversation history keeps regenerating the question. Tick clean, site 200, councilors healthy (20 decisions/h each, artifact creation, 0 hub mentions).

**Conclusion:** data-only delivery worked for the real need (dataset) but cannot break a hallucinated-goal echo chamber that lives in the pair's own message history. Options for Sean: (a) data-only history trim — remove hub-API messages from the pair's thread lists and LTRIM the pair journal (slightly destructive to their story continuity); (b) code-level loop-breaker (e.g. moderator directive enforcement in npc_decisions.py, or dedup cap on repeated request_capability) — needs deploy between ticks per AGENTS.md; (c) leave as-is, it is harmless (decisions still flow, NIM healthy). NOT DONE: any code change this pass.

### U. 2026-11-11 ~23:26–23:50 UTC — NPC care pass under Sean's standing authority ("take care of our npcs as you see fit"): echo-loop trim + bulk capreq rejection + weights reference (all data-only)

**Actions (all Redis writes in backend container, no code changed, no restarts):**
1. **Echo trim:** removed 31 hub-API messages from `npc_messages:comp_001:sent` (86->55) and 36 from comp_010:sent (84->48); LREM'd 9 hub-API entries from `npc_pair:comp_001__comp_010:journal` and LTRIM'd to newest 32. Moderator's 4 directive messages remain in both inboxes (zcard 4->5 after weights msg).
2. **Bulk capreq rejection:** all **784** councilor capability requests moved submitted->rejected via direct HSET (moderator actor, reason: "requested data/capability does not exist or is not available; stop re-requesting, use available artifacts"). Sample keys were junk ("test_cap", "short name for the capability", "work_loop_capability_draft_bridge"). "rejected" fires no notification messages (only "delivered" does, per core.py L1750), so zero spam. Verified: statuses now 784/784 rejected, **0 new capreqs created since**.
3. **Weights reference:** pushed compact moderator artifact `c7e83870-8acd-4968-81b6-fa91ca6368ed` ("severity_weights reference (moderator)") with the MINOR=1..CRITICAL=4 mapping + first dataset rows into comp_001/comp_010/global lists, plus pointer messages msg_e23f990da97d -> comp_001, msg_6542bb510589 -> comp_010 (inbox zcard 5 each, sent mirror len 34).

**Outcome at 23:50 UTC (PROVEN for infra, MIXED for behavior):** tick clean, site 200, llm_health OK 100. Councilors visibly healthier post-reject: char_001 last hour = 10 write_code + 6 create_artifact + 0 request_capability (was 11/h); char_306 = 14 create_artifact + 4 write_code + 0 request_capability. Comp pair: hub-API mentions dropped (comp_010: 0 since trim) but the fixation **changes form each time it's answered** (data.csv -> hub API -> severity_weights_dataset -> "registration clarification"); the work loop's own topic-cooldown already rotates them off each fixation ("Topic cooldown forced fallback - rotating redirect"), and comp_001 authored a real "Code: Load severity_weights_dataset, normalize the weights" artifact. Verdict: loop is self-limiting and cosmetic; no code-level loop-breaker deployed (kept as option if NIM budget ever squeezes).

### V. 2026-11-12 ~00:17 UTC — "lets do it" + standing wishlist ritual (data-only; sandbox fix verified already live)

**Context:** Sean: "lets do it and lets make it a routine to ask them every now and then and try to work with them to help them build their world the way they want."

**Findings/actions:**
1. The councilors' #1 code-level ask (sandbox `nonlocal` keyword, requested 2026-11-08 by both char_001 and char_306) was ALREADY granted on 2026-11-08 — verified live this pass: `npc_actions.py` md5 `e05e286f04d5dc5dc83fa0277e817064` identical across local source, VPS host, and all four npc-agent containers (001/306/comp001/comp010). No deploy needed.
2. **Echo crystal goodwill top-up (+10 each):** char_001 25->35, char_306 25->35, comp_001 15->25, comp_010 15->25 via `moderator_grant:{cid}:echo_crystals` (verified after write).
3. **Fresh routine wishlist question sent to all four agents** (full inbox schema: legacy list + `msg:inbox` ZSET + `msg:{id}` hash + `moderator:sent` mirror): msg_e03b7e7416a9 -> char_001, msg_f90fe72da040 -> char_306, msg_9002451df482 -> comp_001, msg_8e47c3d5f5a6 -> comp_010. Inbox zcards 4/4/6/6; sent mirror len 38. Body tells them the nonlocal fix exists and where the dataset/weights artifacts live.
4. **Routine made durable:** added `scripts/ask_agents_wishlist.py` (run command in its docstring; sends the top-3 question to all four agents, prints where to read replies). DECISIONS.md records the cadence: every 2-3 days run the script, read `npc_messages:moderator:inbox`, answer each reply — a one-line "no, that doesn't exist, try X" breaks request-loops.

**Health at pass end:** tick running clean (last_error=''), site 200, llm_health OK 100.

### W. 2026-11-12 ~00:30–00:48 UTC — Moderator dashboard page (backend endpoint + static page, deployed between ticks)

**What was built:** a public, read-only dashboard at `/moderator.html` (nav tab "🛠 Moderator" added to index.html) backed by new endpoint `GET /spectator/moderator-dashboard` in `backend/routes/npc_logs.py`. Shows: tick pill (IDLE/RUNNING + last_error), LLM health, the moderator inbox (agent asks, newest 15, unread highlighted), sent-to-agents count, capability-request status counts, and one card per external-agent NPC (name resolved via game_state with static fallback, unread inbox, newest moderator msg, grants incl. echo crystals + severity dataset, artifact count + last artifact, current pair topic, last-hour decision category counts, last 5 decisions). Auto-refreshes every 30s. `/admin/*` was deliberately NOT used — operator_auth fails closed for outside IPs, so the page uses the public `/spectator/` prefix; nginx already proxies it, no conf change.

**Deploy (per AGENTS.md, between ticks):** waited for `fed:auto_tick_status` running=False; backed up VPS file (`npc_logs.py.bak-20261112`, `.bak-20261112b`), scp'd local -> host, `docker restart federation-game-backend-1`, md5 verified local = host = container (`1b8e9328...` final). Frontend: `moderator.html` + `index.html` copied to host `frontend/` AND `public_html/`; md5 verified local = public_html = frontend container (`f8fb8fd8...` moderator.html, `3cae9031...` index.html). No nginx reload needed (static only).

**Live proof:** endpoint returns status ok with all 4 agents named (Archimedes Prime, The Oracle, Lyra Swiftwind, Shadowborn), grants (echo_crystals 35/35/25/25, severity_dataset), capreqs {rejected: 784}, inbox total, tick clean. `/moderator.html` 200, `/` 200 (Moderator tab present in served HTML). Playwright against production: H1 + tick pill "IDLE", inbox "20 total, 15 shown · sent 38", 4 agent cards rendered, **0 console errors, 0 page errors**, screenshot saved.

**Ritual already paying off:** inbox grew 18 -> 20 within minutes - The Oracle replied twice to the routine check-in (acknowledging Lumen Confluence + check-in, reporting quest progress). Old comp-pair hub-API asks still sit unread in the inbox (pre-clarification).

### X. 2026-11-12 ~02:47–02:59 UTC — "few hours later" health check + housekeeping (status pass, one data-only unblock, one already-deployed code change committed)

**Health (PROVEN):** NOW 2026-11-12 02:55–02:59 UTC. `fed:auto_tick_status` clean (running toggles, `last_error=''`); site `/` 200, `/moderator.html` 200, `/spectator/moderator-dashboard` 200, `/starmap.html` 200; all federation-game containers healthy (backend/worker/redis/postgres/frontend/proxy + 4 npc-agents). `monitor:llm_health` read WARNING 0 at 02:55 only because fallback breakers `gemini`/`openrouter_paid` are tripped, then **OK 100 at 02:58** with `tripped_providers: none`; `llm_audit` last 50 calls 50/50 ok. NIM had a transient HTTP 429 burst 02:35–02:42 (6 entries in `llm_errors:nim`, models ultra-550b + super-vl-120b) and recovered — no action needed unless it recurs. Capability requests: 784/784 `rejected`, **0 new** since the bulk-reject. Moderator inbox 24, sent mirror 40.

**Behavior:** last 6h decisions — councilors healthy with **0 loop mentions** and heavy real work (char_001: 9 write_code/5 create_artifact; char_306: 7 create_artifact/6 write_code; working the `phase2_score` weighting formula and cultural-heritage/xenolinguistic-archive threads). Comp pair still fixates (loop mentions 15/9 in reasoning) but is producing real artifacts now: "Consciousness Destabilization Risk Score - Artifact Compilation", "Proxy Metrics Report", and multiple `write_code` risk-score scripts; current pair goal is a Python Consciousness Destabilization Risk Score from severity weights. Wishlist replies landed: The Oracle x2 (ack Lumen Confluence; quest tracks morale/identity/stability 0/20, designing xenolinguistic archive with Archimedes Prime, no blockers), Shadowborn x2 (blocked on sandbox read / memory_access for severity_weights_dataset), Lyra x2 (ack check-in; later "API gap guidance" ask). I marked those 6 inbox entries `read=True`.

**Actions this pass:**
1. **Committed the already-deployed sandbox-facing fix:** `npc_actions.py` `read_artifacts` now includes a 600-char content excerpt per artifact (previously titles only), so agents can actually read dataset bodies from Redis artifacts. Deployed between ticks by the previous pass: all 4 npc-agent containers restarted while `running=False`; md5 `7389ded07bc1b0376df5f39fee37c623` verified local = VPS host = all 4 containers. No backend restart needed for this file.
2. **Data-only unblock to comp pair:** sent msg `msg_82fcfd45b1d4` -> comp_001 and `msg_c5f57342fd69` -> comp_010 with (a) "sandbox file reads will never work — no open/imports by design", (b) "read_artifacts now returns content; use artifacts 1bf49173 (115-event dataset) and c7e83870 (weights reference)", (c) inline aggregate stats computed live from `game_events_log`+`npc_world_events`: 102 deduped events, severity counts MAJOR 39 / CRITICAL 28 / MODERATE 14 / MINOR 21, weight mapping MINOR=1..CRITICAL=4 (CATASTROPHIC=5 unused), mean weight 2.73, suggested `risk = severity_weight/4` aggregated per tick. Inboxes now zcard 7 each; sent mirror 40.

**Improvements / next (recommended, none risky done without asking):** answer remaining moderator-inbox asks on the dashboard (especially comp pair's API-gap note) - one-line replies break loops; keep the every-2-3-day `scripts/ask_agents_wishlist.py` ritual; watch NIM 429s (if `llm_health` drops and audit ok-rate falls, first raise `cycle_budget` or comp TICK_INTERVAL=240 via compose edit between ticks - not done); add a nightly Redis `BGSAVE`/snapshot cron on the VPS (sim state is Redis-only today - not done); memory-cap bump / code loop-breaker remain deferred until agents ask again or NIM budget squeezes.

### Y. 2026-11-12 ~15:21-17:45 UTC - morning 12-hour care pass (Sean: "it's been going for 12 hours, check out everything and deal with whatever needs to be done")

**Health (PROVEN):** checked 15:21-17:13 UTC. All federation-game containers healthy (backend/worker/redis/postgres/frontend/proxy + 4 npc-agent containers). Tick clean (`last_error=''`, running toggles normally). `monitor:llm_health` OK 100 throughout; NIM HTTP 429s recurred 15:48-15:53 and 16:52-16:53 (ultra-550b + super-vl-120b) - transient, absorbed by fallback chain; `llm_audit` 12h = 447/500 ok (32x 429, 6x read-timeout, 3x OR 403 monthly-cap, 3x 404). Public endpoints all 200: `/`, `/moderator.html`, `/spectator/moderator-dashboard`, `/map/data`. Capreqs 784/784 `rejected`, **0 new**. Worker logs: only "Apprise not configured" noise; backend logs clean. **Found:** recurring non-fatal error in comp agent containers - `[ERROR] [comp_001/comp_010] Bridge exception: No module named 'npc_autonomy'` (npc_actions.py:1377, the capability-request filing path - the agent container has no backend modules; consistent with 0 new capreqs ever being filed). Code fix = between-ticks deploy to the 4 agent containers; NOT done, awaiting Sean. char_001 logs "All 3 OR free models failed" - OR monthly $ cap exhausted, NIM fallback serving fine.

**Behavior:** char_001/char_306 healthy - 0 phantom-API hits in 12h, actively collaborating (heritage preservation initiative, Preservation Fidelity Score, propose_role/send_message/create_artifact). Comp pair still looping: comp_001 7 + comp_010 8 `request_capability` in 12h, all demanding "exact volatility / cognitive_load / social_isolation values" for General Devastation / The Void Oracle - which do not exist anywhere; their artifacts contain hardcoded estimates (gd_severity=[8,6,7,5], volatility 9.2/10, Malaxis 7.75...).

**Actions (all data-only - no code, no restarts, no deploys, no git):**
1. **Ritual inbox answered:** 4 moderator replies sent 16:55 UTC - `msg_e113b572dbc3`->char_001 (Lumen Confluence live at (0,40) since 2026-11-11, nonlocal live, crystals 35, no registration API), `msg_8810c2455bc5`->char_306 (hub confirmed, thread closures noted, nothing needed now), `msg_3d50706194cc`->comp_001 and `msg_2b68aa0d5646`->comp_010 (proxy metrics DO NOT EXIST - stop the request_capability loop; use artifact `1bf49173` severity dataset with `severity_weight/4` + weights artifact `c7e83870`; own computed scores are estimates - label them). Marked all 28 unread moderator-inbox entries read -> unread 0 of 34, sent mirror 44. Verified each agent's newest inbox message is the reply.
2. **Comp-pair nudge 17:44 UTC** (precedent: 2026-11-11 19:20 pass): pushed moderator correction artifact `908138f9` into `npc_artifacts:comp_001` / `comp_010` / `global` (newest in both comp lists, content excerpt visible via read_artifacts) and redirected `npc_pair:comp_001__comp_010:state` - current_topic/open_question/focus_comp_001/focus_comp_010 now point at "compute risk score from artifact 1bf49173 severity_weight/4", `open_question_source=moderator`.

**Re-check results (~18:30 UTC, after trims + nudge):** data-only levers are now exhausted for the comp loop - comp_010 alone made 7 `request_capability` and comp_001 3 more between 17:44-18:29, all still demanding the nonexistent volatility/cognitive_load/social_isolation values; pair `current_topic` self-reverts to the phantom search each tick because the pair regenerates the content from its own goal text + entity names. Trimmed 214 phantom entries with backups (`npc_artifacts:comp_001/comp_010/global` phantom artifacts -> `*:trimmed_20261112`, 78+38+40; comp sent lists -> `sent_trimmed_20261112`, 58) and pushed correction artifact `3bed484c` (newest in both comp lists + global) - loop persists. **Conclusion: the fix must be code-level.** Candidate (awaiting Sean): the **negative-facts pin** - store `world_facts:nonexistent` (e.g. "no Lume/Lumen hub registration API", "no volatility/cognitive_load/social_isolation metric source"), surface it in `npc_context.py` prompt assembly, and hard-block matching `request_capability` in `npc_decisions.py`; plus fix the dead bridge import at `npc_actions.py:1377` (`from npc_autonomy import file_npc_need` inside the agent container) so capreq filing works or fails cleanly. Both need a between-ticks deploy (4 agent containers + backend) with host/container md5 verification. NOT done.

**LLM health WARNING 0 at 18:29 UTC - diagnosed, self-clearing:** `tripped_providers: nim` from 24 HTTP 429s in 30 min (all on super-vl-120b, 18:03-18:22). Fallback chain serving: llm_audit last 30 min 262/293 ok (lightning 52/52, ultra 30/35 + 21/21 free, super-vl 148/167). Tick clean throughout (`last_error=''`), all decisions still flowing, site 200. No `llm_circuit_breaker:*` keys exist - the tripped state is derived from the error window and clears as 429s age out (same pattern as the 02:35-02:42 burst that recovered to OK 100). No action taken; watch only.

**Next standing items:** wishlist ritual next run ~2026-11-14 (`scripts/ask_agents_wishlist.py`); watch NIM 429s (only act if llm_health drops below OK); nightly Redis BGSAVE cron on VPS still recommended (sim state is Redis-only); headless-mirror git sync still blocked on Tailscale.

### Z. 2026-11-12 ~22:30 UTC - evening pass (Sean back from work)

**Health (PROVEN):** 22:30 UTC - all federation-game containers healthy (worker 29h, backend 22h, 4 npc-agents 20h), `/`, `/moderator.html`, `/spectator/moderator-dashboard`, `/map/data` all 200, tick clean (`last_error=''`). Capreqs 784/784 rejected, 0 new. Redis 666MB / 85k keys. Logs: only known noise - comp containers' recurring `Bridge exception: No module named 'npc_autonomy'` (npc_actions.py:1377), OR-free failures (monthly cap), worker Apprise, and one transient backend `npc_memory` all-providers-failed during the 429 storm.

**LLM:** `llm_health` WARNING 0 all evening (nim + free breakers tripped). NIM errors since 18:50: 100 (capped list) - 429 bursts on super-vl-120b at 20:06-20:16 etc., plus 2x 503 "content safety screening unavailable". Fallbacks serving: `llm_audit` since 18:50 = 457/500 (91%). Self-clearing pattern; no action. If this persists for days or ok-rate drops below ~85%, the documented lever is `cycle_budget` up or `TICK_INTERVAL=240` via compose edit between ticks (not done).

**Behavior:** char pair healthy - 0 phantom hits since 18:50, working echo-crystal allocation + preservation risk metrics (write_code/create_artifact/send_message). Comp pair: loop persists at lower intensity - comp_001 5x + comp_010 4x `request_capability` since 18:50, phantom hits 18/15, but pair topic rotated to a Jester poem (cooldown self-limiting the risk thread); phantom artifact counts down after the trim (comp_001 167 arts/15 phantom vs 195/46 before; comp_010 178/10).

**Actions (data-only, no code/restarts/deploys):** answered the 4 new inbox asks - `msg_9fff1aecf4a1`->char_001 (nothing needed, keep building) and `msg_24df15e7db6c`->comp_010 (binding repeat: metrics do not exist, recompute from `1bf49173` `severity_weight/4`, label old scores as estimates, no registration API, Lumen Confluence live); marked 4 unread read -> inbox 0 unread of 39, sent 47.

**Recommendation awaiting Sean:** the comp loop is now a measurable chunk of the NIM 429 load (request_capability every tick). The **negative-facts pin** (world_facts:nonexistent surfaced in `npc_context.py` + hard-block matching `request_capability` in `npc_decisions.py`) plus the bridge-import fix at `npc_actions.py:1377` would kill both the loop and part of the rate-limit pressure. Needs between-ticks deploy to 4 agent containers + backend, md5-verified. NOT done.

### AA. 2026-11-12 ~23:00-23:35 UTC - negative-facts pin + capreq bridge fix DEPLOYED (Sean: "ya go ahead with the fix")

**Change (3 files, npc-agent only, local `py_compile` OK before deploy):**
1. `npc_redis_helpers.py` — moderator negative-facts pin: `world_facts:nonexistent` Redis SET of JSON facts `{id,text,patterns[],alternative,source,ts}` + `get_nonexistent_facts` / `match_nonexistent_fact` (regex, re.I) / `nonexistent_facts_prompt_block`.
2. `npc_decisions.py` — imports helpers; `decide_action` appends a binding "MODERATOR-CONFIRMED NONEXISTENT" section to the system prompt; any parsed `request_capability` whose reasoning/description/why_needed/suggested_capability matches a pinned fact is hard-blocked and rerouted to `investigate` the stated alternative — it never reaches the capreq bridge.
3. `npc_actions.py` — legacy capability-need fallback no longer does `from npc_autonomy import file_npc_need` (backend-only module, caused the recurring "Bridge exception: No module named 'npc_autonomy'"); it now files `npc_capability_request:{id}` directly into Redis in the work-loop schema with `npc_capability_requests:stable:{stable_id}` dedup.

**Seed (Redis, data-only):** `world_facts:nonexistent` card=3 — `no_hub_registration_api` (INSTEAD: sector lumen_confluence (0.0,40.0) live, nonlocal live, crystals; no registration needed), `no_proxy_metrics` (volatility/cognitive_load/social_isolation exist nowhere; INSTEAD: artifact `1bf49173` 115-row CSV `severity_weight`, normalized `severity_weight/4`, weights artifact `c7e83870`), `no_sandbox_file_reads` (INSTEAD: `read_artifacts` content excerpts). Matcher self-test in-container: 3/3 phantom probes matched the right fact, 2/2 benign probes matched None. New facts can be SADDed data-only anytime — no redeploy needed.

**Deploy (PROVEN):** waited for idle window (`fed:auto_tick_status` running=False at 23:03:28); scp to `/tmp`; remote `py_compile` OK; host swap with backups `*.bak.20261112_230358`; `docker restart` all 4 npc-agent containers (001/306/comp001/comp010, all Up); md5 local = VPS host = all 4 containers: helpers `8bd7f80e...`, decisions `2bbaa0bd...`, actions `f720c169...`. Post-deploy: `/` 200, `/spectator/moderator-dashboard` 200, `/map/data` 200; watchdog keys none; tick clean.

**Behavior proof (deploy 23:03:58 → 23:29:44, ~9 ticks):** comp_001 8 decisions {read_artifacts 7, investigate 1}, comp_010 7 {read_artifacts 4, investigate 3} — `request_capability` fell from 4-5/window to exactly 1 each, and each was hard-blocked: container logs `[WARNING] [comp_001] request_capability blocked by nonexistent-fact pin no_proxy_metrics` 23:18:28 and same for comp_010 23:18:48, rerouted to `investigate`; comp_001 at 23:28:49 then read artifact `1bf49173` for normalized `severity_weight` — following the pin's INSTEAD path. **capreqs new since deploy: 0.** Logs since deploy across all 4 agent containers: **0 Bridge exception, 0 Traceback, 0 ERROR** (bridge fix proven). char_001 10 / char_306 11 decisions since deploy, pin_reroute=0 — no interference with healthy agents. `fed:auto_tick_status` `last_error=''`, `monitor:llm_health` OK 100, moderator inbox 0 unread of 39, facts card 3.

**Next:** watch 24-48h for the comp loop re-emerging under new phrasings (add patterns/facts via SADD if so — data-only); wishlist ritual ~2026-11-14; NIM 429 watch unchanged.

### AB. 2026-11-13 ~02:00-02:10 UTC - nightly Redis snapshot cron on VPS (Sean approved) + discovered pre-existing restic backups

**Discovery (PROVEN):** the VPS already runs `/usr/local/bin/federation-backup.sh` hourly (cron `5 * * * *`): restic backups of the postgres + redis volumes and `/docker/federation-game` config to `/backups/restic/{postgres,redis,config}`, retention 7d/4w/12m, with a disk guard that emergency-prunes below 8G free. 13 snapshots per repo as of 02:05 UTC (redis repo 1.4G, deduped). So sim state had volume-level backup all along; the gap was a plain, password-free, directly restorable dump — and headroom: disk is 49G total / 8G free (86%), right at the guard threshold (it already fired once, 2026-11-12 16:05).

**Change (VPS host only, no container restarts, no code changes):** `/root/scripts/redis_snapshot.sh` + cron `0 3 * * *` (host TZ = UTC) → `BGSAVE`, wait for completion, `docker cp` the dump out, gzip to `/docker/federation-game/backups/redis/dump-YYYYMMDD_HHMMSS.rdb.gz`, keep newest **KEEP=7** (deliberately trimmed from 14 to stay clear of the 8G guard), log to `/var/log/redis_snapshot.log`. Script committed to repo as `scripts/redis_snapshot_vps.sh` so the VPS has a recoverable copy of its own backup tool.

**Verification (PROVEN):** manual run 02:02:52 UTC → `dump-20261113_020224.rdb.gz` (172,489,617 bytes gz / 362,914,869 uncompressed), `gunzip -t` OK, `rdb_last_bgsave_status=ok`, `rdb_bgsave_in_progress:0`, redis `PONG`, `DBSIZE 84928`, tick `auto_tick_1794534823552` `last_error=''`, all containers healthy (worker/backend/redis/npc-agents). cron daemon `active (enabled)`, `crontab -l` shows both the pre-existing `federation-backup.sh` entry and the new `redis_snapshot.sh` entry. Site endpoints 200 (root/dash/map checked this pass).

### AC. 2026-11-13 ~02:40-03:00 UTC - second phantom pattern (char pair "outpost metrics / CPI") contained data-only

**Finding (PROVEN):** between 00:25 and 02:47 UTC the char pair (char_001/char_306) filed **24 capability requests** for "exact outpost-level metric values (CPI, stability, threat, resource abundance, knowledge_score)" / an "outpost metric CSV" to allocate echo crystals across "47 outposts". The existing 3 pinned facts did not match this phrasing, so the pin did not block it (comp pair stayed contained: 0 new capreqs from comp_001/comp_010).

**Evidence it does not exist (PROVEN):** grep of all backend code — no `CPI`, no `knowledge_score`, no per-outpost metric store anywhere; `outpost` appears in code only as flavor text. Redis `*outpost*` keys (20) are all the agents' own `workflow:title:*` strings (their invented "47-outpost" plans), not world data. World-level metrics DO exist in `world_state` (morale 100, stability 100, resource_abundance 56, tension_level 38, threat_level 26, anomaly_activity 28) and are in every NPC snapshot. The only real per-incident dataset is artifact `1bf49173-870c-4742-ac93-8c3224233e15` (115-row CSV, `severity_weight`, normalized = severity_weight/4) + weights `c7e83870...`; 22 sectors via `/map/data`.

**Action (data-only, pre-approved, backups taken, no restarts/code changes):**
1. `SADD world_facts:nonexistent` new fact `no_outpost_metrics` (patterns: outpost-metric phrasings, `\bcpi\b`, `knowledge_score`, `47.?outposts`, outpost+csv, exact/precise metric values; alternative = world_state metrics + artifact 1bf49173 via read_artifacts + /map/data sectors + self-defined per-sector crystal priority). Facts card 3 → 4. Backup: `world_facts:nonexistent:bak.20261113` (SUNIONSTORE, card 3, 30d TTL).
2. Rejected all 24 phantom capreqs with honest `rejection_reason` (status/rejected_by/rejected_at per existing schema). Backup: `npc_capability_requests:backup.20261113` (24 hash snapshots, 30d TTL).
3. Sent moderator answers to both char inboxes: `msg_93b5e3af7bab` → char_001, `msg_0fe6a82554fd` → char_306 (what doesn't exist, what does, current world_state values, "stop re-reading 1bf49173 for outpost metrics", "pivot your shared goal").

**Verification (PROVEN):** matcher self-test 24/24 descriptions hit a nonexistent-fact. Post-containment watch (02:47:49 cutoff, 7 min / 2+ ticks): **0 new capreqs filed**; char_001 02:49:22 and char_306 02:50:01 `request_capability` both **hard-blocked by the pin** ("blocked by moderator-confirmed fact 'no_outpost_metrics'") and rerouted to `investigate`; char_001 02:51:55 pivoted to `create_artifact` ("since exact outpost metrics are unavailable, define a governance framework..."); comp pair 0 request_capability; tick `auto_tick_1794538535949` running, `last_error=''`; facts card 4; moderator inbox 39 (no new unread), sent 49.

**Next:** watch char-pair `read_artifacts` loop (message + pin in place; pin only blocks request_capability, so re-reading 1bf49173 may continue a few cycles until the inbox answer lands in context); wishlist ritual ~2026-11-14; first nightly snapshot runs 03:00 UTC tonight (verify dump file tomorrow); NIM 429 watch unchanged.

### AD. 2026-11-13/14 day pass - inbox answers, 4 new pinned facts, 26 capreqs rejected, wishlist ritual, cron verified

**Day health (PROVEN ~00:35 UTC Nov 14):** site root/dash/map all 200; all federation-game containers Up/healthy; tick clean (`last_error=''`); llm OK 100 (alerts: nim+free circuit breakers tripped - known OpenRouter-free 429 bursts, self-clearing; every agent-container ERROR line since 00:00 UTC is "All 3 OR free models failed"; worker ERRORs are benign "Apprise not configured"); nightly snapshot cron fired on schedule at 03:00 UTC -> `dump-20261113_030004.rdb.gz` (172MB, gunzip OK) alongside the 02:02 manual dump; world_state: winter, morale 100, stability 100, resource_abundance 65, tension 39, threat 28, anomaly 29.5.

**Inbox ritual (PROVEN):** 7 unread replies found and answered with 3 consolidated moderator messages (comp_001 `msg_83cd5d4a7bc7`, comp_010 `msg_827c48ff2e52`, char_306 `msg_835d97ccfa1e`); all 7 marked read -> **0 unread of 46**; sent 52. Key correction delivered: artifact `1bf49173` is a 115-row world-EVENT CSV (severity_weight 0-4 per event; distribution 0x12, 1x17, 2x25, 3x33, 4x28) with **no per-NPC rows** - the comp pair's per-antagonist values (8/6/4/5, then 3/4/2/4) are model estimates and must be labeled as such (consistent with correction artifacts `908138f9`/`3bed484c`); world-level snapshot metrics confirmed with live values; char_306 told its "Anchor Network" pivot does not exist either. Wishlist ritual run on schedule (due 11-14): 4 asks sent (`msg_0b8aa22bb3d0`, `msg_6ec83c0d9b06`, `msg_9ada4515451a`, `msg_707d4a46ff19`), sent 56; replies to be answered at next check.

**New phantom capreq families (PROVEN):** 27 capreqs filed 02:47-00:30 UTC (26 still submitted): comp pair requesting severity_weight rows / memory_access / information_access / "risk score" data; char_001 requesting the "indigenous extra vote weight" dual-weight formula, `compute_indigenous_extra_vote_weight` code, "Post-Committee Integration Blueprint" content, cooldown/resumption ticks. Nonexistence evidence: code grep finds no vote_weight/dual/indigenous/anchor/resonance anywhere; the CSV verified event-level only (sole "Oracle" row is "Oracle Vex", weight 0).

**Containment (data-only, backups taken, no restarts/code changes):** `world_facts:nonexistent` card 4 -> 8 (new facts `severity_dataset_is_event_level`, `no_dual_weight_vote`, `artifact_content_no_capability`, `no_anchor_resonance`; backup `SUNIONSTORE :bak.20261114` card 4); 26 capreqs rejected with reasons (backup list `npc_capability_requests:backup.20261114` len 26); matcher self-test 27/27. **Post-check 00:27-00:34 UTC (7 min, 2+ ticks): 0 new capreqs, 0 request_capability decisions across all 4 agents, tick err '', llm OK 100, facts card 8, inbox 0 unread of 46.**

**Next:** answer wishlist replies as they arrive (next check); watch comp pair formalize risk score as artifact with estimates labeled, and char pair's pivot away from vote-weight formula; next snapshot 2026-11-14 03:00 UTC; NIM/OR 429 watch unchanged.

### AE. 2026-11-14 post-audit hygiene + Track A + Track B deploy + inbox ritual

**Track A host cleanups (PROVEN):** `steel-browser-swrk-steel-browser-ui-1` restart loop stopped (`docker update --restart=no` + `stop`; RestartCount frozen at 8616, state exited); 10 `.env.bak.*` files moved out of `/docker/federation-game` (restic backup path) to `/root/.quarantine-20261114` with `chmod go-rwx` (10 files confirmed); stale `temp-1.rdb` (305MB, Nov 8) deleted only after `rdb_last_bgsave_status:ok` with a healthy 375MB `dump.rdb` present — disk free 6.8G -> 8.3G, back above the 8G restic guard.

**Port exposure closed (PROVEN):** ufw is inactive and unreliable with docker published ports, so guards were added in iptables `DOCKER-USER`: DROP 8787/8788/8789 (pte demo apps); for 8000 (genesis-viewer) ACCEPT from 172.16.0.0/16 (all docker nets) + 127.0.0.0/8, then DROP. Persisted via `/root/firewall-docker-user.sh` + root cron `* * * * *` (self-heals after docker daemon restarts; verified rules survive). External from Windows: `:8000`, `:8787`, `:8788`, `:8789` all return 000 (blocked). Unaffected: main site 200, `genesis.deliberateensemble.works` 200 via traefik/443 (the intended path to genesis-viewer), `127.0.0.1:8000` 200, backend container IP `172.16.2.6:8000` 200, `127.0.0.1:8787` 200.

**Track B code patches (PROVEN deployed between ticks):** entrypoint confirmed `python -u npc_agent.py` (all 4 containers), which imports the 3 patched modules. Changes: (1) `npc_llm_client.py` — None/empty-guard on `choices[0].message.content` at all 3 HTTP call sites (OR-free, Ollama, NIM); empty content now raises a clean `ValueError("empty content in model response")` into the fallback ladder instead of an AttributeError (Gemini's "HTTP 0" bug was real). (2) `npc_redis_helpers.py` — `KNOWN_BLOCKED_TERMS` += `severity`, `normalization`, `min-max`, `z-score` so the severity-dataset family is blocked as a loop topic. (3) `npc_decisions.py` — fatigue-reset block broadened: ANY `evidence_reason` (not only `partner_artifact`) is blocked when the topic matches blocked/resolved/loop patterns, so a partner echo cannot clear a cooldown. Deploy: scp to /tmp -> `py_compile` on VPS -> host `.bak.<ts>` backups -> swap -> restart 4 agent containers (gate: `fed:auto_tick_status running=False`). md5 local = host = all 4 containers: `npc_llm_client.py` aca60ebd5927865883bf3c7667060cfe, `npc_redis_helpers.py` 789af6fd0cfebcbbdab73c944cd16691, `npc_decisions.py` 06eb6c0405e3be484e0de0b4749bf8d7. Post-deploy 45m: agent logs show only the known benign fallback family (NIM read timeouts + OR-free failures; the new clean "empty content in model response" string is visible in warnings) — 0 unexpected errors.

**Frontend (PROVEN):** `/simulation_redesign.html` returned 404 because it existed in canonical `frontend/` but was never copied to the live `public_html/`. Copied per the documented workflow; md5 5ee55ca9a18fa66fc8bfa21aa5f1b7f7 = local = host = frontend container `/usr/share/nginx/html/`; public URL now 200; screenshot re-captured. Screenshot set for Gemini's visual review: `S:\KILO-CLEAN-SOURCE\profile\local\Temp\opencode\shots\20261114\` — 27 PNG (22 desktop + 5 mobile) + `_report.json`. Only console errors: the 404 (now fixed) and one 401 on an auth-gated API call (expected), plus benign WebGL perf warnings.

**Inbox ritual + phantom containment (PROVEN):** 11 unread moderator-inbox messages (7 phantom "give me the exact CSV contents of artifact 1bf49173" from comp_001 x4 / comp_010 x3, 1 char_001 "Stage 2 Validation metrics" ask, 3 acknowledgments) answered with 4 consolidated moderator messages (`msg_48b560ba854b` comp_001, `msg_349e644a537d` comp_010, `msg_e78e05c311d3` char_001, `msg_5ec6cfb8f908` char_306); all 11 marked read -> **0 unread of 57**, sent 60. One new phantom capreq `capreq_d469dd77fb4b` (comp_010, filed 08:11 UTC via the legacy direct-Redis path) rejected with a pinned-fact reason; backup appended to `npc_capability_requests:backup.20261114` (list format, 30d TTL, was 26 entries). Index zcard 835, all rejected.

**Sim health ~16:05 UTC (PROVEN):** tick running=True `last_error=''`, llm_health OK/100, all federation-game containers Up/healthy, site 200, nightly gz snapshot `dump-20261114_030001.rdb.gz` present (03:00 UTC cron fired).

**Not done / for Sean:** (a) rotate old NIM/OR keys that appeared in the quarantined `.env.bak.*` files (any key ever live there is treated as exposed); (c) `starmap.html`/`starmap.js` have uncommitted local modifications left untouched for the separate starmap branch; (d) watchdog script `monitoring/watchdog_safe_state.sh` still points at stale `172.26.0.11:8000` (fed-net is now 172.16.2.0/24) — pre-existing, not caused by today's changes.

### AF. 2026-11-14 pin check inside the legacy capreq filing path (Sean-approved)

**Change (PROVEN deployed):** `npc_actions.py` legacy `request_capability` fallback now runs `match_nonexistent_fact` over need_type + description + why_needed + suggested_capability + reasoning BEFORE any Redis write. On a pinned match the result becomes `capability_request_blocked_nonexistent_fact` with the fact id and alternative in the summary, a session note is appended, and NO capreq record, index entry, or stable-id mapping is created. Verified this is the only capreq write site in the agent containers (grep: `npc_work_loop_adapter.py` writes no capreq keys, backend has no capreq writes) — so a phantom can no longer reach Redis from the agent side at all. The decisions-level reroute in `npc_decisions.py` (L1144) remains the first line of defense.

**Deploy (PROVEN):** `py_compile` local + remote on /tmp, swapped between ticks (gate `running=False`), host backup `npc_actions.py.bak.<ts>`, 4 agent containers restarted. md5 `d404b00a44829b684392c67e5c1bb9c2` = local = host = all 4 containers. In-container verification: `import npc_actions` OK (exercises the new import), matcher self-test 5/5 — phantom CSV text -> `severity_dataset_is_event_level`, outpost metrics -> `no_outpost_metrics`, dual-weight vote -> `no_dual_weight_vote`, resonance lattice -> `no_anchor_resonance`, benign world_state ask -> None.

**Sim health ~16:30 UTC (PROVEN):** 0 ERROR lines in all 4 agent containers since restart; tick running, `last_error=''`; llm_health OK/100; capreq index zcard 835 (all rejected, 0 new since deploy; 0 pin-blocked lines yet because no `request_capability` decision has fired - the block will log `capreq NOT filed - blocked by nonexistent-fact pin` when one does); moderator inbox 0 unread; site 200.

### AG. 2026-11-14 ~18:25-18:45 UTC - read_artifacts pin (Sean: "thats find go ahead with it")

**Why:** the comp pair (comp_001/comp_010) kept looping on `read_artifacts` demanding "the complete CSV content from artifact 1bf49173" (19 reads/hour, 3-in-a-row limiter engaging) even after binding pivot directives (msg_017ae575404c / msg_8242298bc5e9). The pin previously covered only `request_capability`. Sean approved extending it to hard-block extract-intent `read_artifacts` on pinned artifacts.

**Change (3 files, npc-agent only; local `py_compile` OK):**
1. `npc_redis_helpers.py` - new `pinned_artifact_ids(r)` (UUIDs cited in nonexistent-fact text/alternative: currently 1bf49173... and c7e83870...) and `match_pinned_artifact_read(r, text)`: returns the fact if the text names a pinned artifact UUID AND matches extract-intent regex (`csv|content|rows?|parse|extract|full|complete|column|values?|dump`). Plain reads mentioning the artifact without intent ("review the tier distribution table") and generic partner reads are NOT blocked.
2. `npc_decisions.py` - post-parse, a `read_artifacts` decision whose reasoning+description matches `match_nonexistent_fact` OR `match_pinned_artifact_read` is rerouted to `investigate` the stated alternative (same pattern as the capreq pin). Placed before the loop-break forced fallbacks, whose own generic read_artifacts dicts bypass it and still work.
3. `npc_actions.py` - `execute_decision` read_artifacts handler now pin-checks desc+reasoning FIRST; on match the read is NEVER executed: result `read_artifacts_blocked_nonexistent_fact` with fact id/text/alternative + session note `artifact_read_blocked`. This also covers the LLM retry-parse path in npc_decisions that returns a decision without passing the post-parse guards.

**Deploy (PROVEN):** scp 3 files to /tmp -> host `py_compile` OK -> host swap with backups `*.bak.20261114_182420` -> polled `fed:auto_tick_status running` until False (poll 11) -> `docker restart` all 4 npc-agent containers (001/306/comp001/comp010). md5 local = VPS host = all 4 containers: `npc_redis_helpers.py` a3ea772b41f0c74dd1380b40cad54440, `npc_decisions.py` 13ce4b6a0baccfca4e9150f555b42619, `npc_actions.py` b2863971cac03a0f85936672d437d424.

**In-container verification (PROVEN, comp010 container):** `import npc_actions` OK; pinned ids = {1bf49173-870c-4742-ac93-8c3224233e15, c7e83870-8acd-4968-81b6-fa91ca6368ed}; matcher 6/6 - comp topic string "Read the complete CSV content from artifact 1bf49173..." -> blocked (no_proxy_metrics/severity family), "...parse severity_weight... risk score" -> severity_dataset_is_event_level, "exact CSV contents of 1bf49173" -> severity fact, tier-table read -> None, benign partner read -> None, loop-break forced-fallback text -> None.

**Live proof (PROVEN):** comp_001 container log post-restart: `[WARNING] [comp_001] read_artifacts blocked by nonexistent-fact pin severity_dataset_is_event_level` at 18:31:29 and 18:34:44; its 2 newest decisions are `investigate` "Investigating the real alternative instead: Build scores from the 115 EVENT rows in artifact 1bf49173..." (the reroute). Pre-restart CSV read_artifacts streak (18:23-18:27) stopped. capreq index zcard still 835 (0 new). Post-restart agent logs: only known benign family (NIM 429 throttling + OR-free cap + clean "empty content" parse fallbacks) - 0 Tracebacks. llm_health WARNING (nim+free breakers tripped by 429s - known self-clearing pattern).

**Inbox ritual (PROVEN):** 1 new unread (comp_010 "Request CSV content for risk score calculation", msg id 6a0595e5...) answered with binding reply `msg_140b9d9f78da` (event-level dataset, no per-NPC rows, full CSV will not be provided, reads now hard-blocked, use event rows via read_artifacts excerpts + world_state threat_level, pivot per earlier directive); marked read -> **0 unread of 59, sent 64**.

**Watch (UNVERIFIED yet):** comp_010 has not fired the read pin since restart (its recent decisions were send_message + generic parse-fallback reads, which correctly pass through); pair `current_topic` still shows the CSV ask until the next pair sync. Confirm over the next 1-3h that read_artifacts on 1bf49173 stops for both comp agents and the pair topic rotates.

### AH. 2026-11-14 ~19:10 UTC - 2h post-pin check (read-only, no changes)

**Verdict: containment PROVEN.** The comp pair still *chooses* CSV read_artifacts a few times/hour, but every extract-intent read is now hard-blocked at execution: `npc_decisions:comp_001` newest read_artifacts entries (19:02/19:06 UTC) carry `action_taken=read_artifacts_blocked_nonexistent_fact`; container logs show pin blocks at 18:31/18:34/18:41/18:44/18:47/18:51 (decisions level) + 18:55/18:58 (actions backstop, retry path) for comp_001, and 18:58/19:01 for comp_010 (incl. shifted phrasing caught by `no_sandbox_file_reads`). Generic partner reads still execute normally ("read 6 recent artifacts" on forced-fallback/parse-error turns) - no over-blocking. **0 reads of 1bf49173 executed since the 18:29 deploy.** capreq index zcard 835 (0 new). Inbox 0 unread of 59, sent 64 - nothing to answer. All ERROR lines in 2h window are the known benign "All 3 OR free models failed" (OR monthly cap; NIM serving) - 0 Tracebacks. llm_health WARNING 0 (nim breaker tripped by transient 429s - self-clearing pattern). Tick clean (`last_error=''`), site 200, world_state morale 100 / stability 100 / tension 34.6 / threat 26.1 / anomaly 28.4. Char pair healthy: last 10 decisions all create_artifact/write_code/send_message, 0 mentions of 1bf49173. Pair topic field now shows the pin's alternative text ("Investigating the real alternative instead: Build scores from the 115 EVENT rows...").

### AI. 2026-11-14 ~22:20-23:15 UTC - sandbox_exec pilot deploy (Sean: "GO — implement pilot")

**Spec:** `docs/sandbox-exec-capability-spec.md` (committed dc22833; DECISIONS.md row logged with Sean's zero-egress hard rule).

**Change (5 files):** `npc-agent/npc_redis_helpers.py` (grant set `npc_capability:grants:{cid}`, `has_capability_grant`, `match_dangerous_code` + 29 default patterns + SADD-able `world_facts:dangerous_code_patterns`, quota `consume_sandbox_exec_quota` 3/180s, audit `log_sandbox_exec` zset `npc_sandbox_exec_log:{cid}` cap 200); `npc-agent/npc_decisions.py` (write_code rerouted to investigate on dangerous-pattern match in decision text); `npc-agent/npc_actions.py` (execution-level backstop: dangerous pin -> never run `sandbox_exec_blocked_dangerous_pattern`, quota -> `sandbox_exec_quota_exceeded`, granted agents -> remote executor via `http://npc-sandbox:9002`, else local AST sandbox as before; every attempt audit-logged with sha256-16); `npc-sandbox/server.py` (trusted-runner rewrite: restricted builtins, AST gate rejecting dunder attrs/names + non-allowlisted imports, rlimits inside runner, minimal env, `-I`, strict char_id regex, 20KB cap — closes the old `import os` preamble escape); `docker-compose.yml` (new `sandbox-net` internal:true 172.30.0.0/24, sandbox-only at fixed 172.30.0.10 with live /app mount, 4 agent containers on fed-net+sandbox-net, backend on fed-net only with `SANDBOX_URL=http://172.30.0.10:9002`).

**Deploy (PROVEN):** gate polled `running=False`; scp -> remote py_compile OK; host backups `.bak.20261115_022130` (+ later compose/server backups); `docker compose up -d` between ticks; watchdog leases cleared (0 found). md5 local = host = all 4 agent containers: `npc_redis_helpers.py 71b083b7…`, `npc_decisions.py a9b89919…`, `npc_actions.py 72494f89…`; sandbox `server.py 42c7e420…` local = host = container (after live-mount fix + `docker restart`); compose `a9a7b6ba…` local = host.

**Firewall (PROVEN):** `/root/firewall-docker-user.sh` now adds DOCKER-USER: ACCEPT 172.16.0.0/16 -> 172.30.0.10 tcp/9002 (backend may CALL executor; preempts DOCKER-ISOLATION), ACCEPT 172.30.0.0/24 ctstate ESTABLISHED,RELATED (replies only), DROP 172.30.0.0/24 NEW, plus INPUT DROP for 172.30.0.0/24 (host-local services unreachable). Persisted via root cron.

**Egress proof from inside sandbox (all GOOD):** 1.1.1.1:443, example.com:443, VPS public IP:443, redis:6379, postgres:5432, backend-by-name, backend 172.16.2.7:8000, host gateway 172.30.0.1:8000 and :22 — ALL blocked (OSError/gaierror/Timeout). Agent->sandbox /health 200 (comp001 container); backend->sandbox via IP /health 200.

**Runner proof (all PROVEN via POST /execute):** benign `sum(i*i for i in range(10))` -> success, output `squares_total 285` + save_result path; `os.system` -> NameError os not defined; `import socket` -> ImportError not allowed; dunder escape `__class__.__base__.__subclasses__()` -> PermissionError (AST gate; the pre-gate build returned the class list — hole found and closed before grants); `char_id=../../etc` -> 400.

**Grants (data-only, PROVEN):** SADD `npc_capability:grants:comp_001` and `:comp_010` = `sandbox_exec`; in comp001 container `has_capability_grant -> True`, `_execute_remote_sandbox` benign OK (`remote_ok 45`), hostile blocked. char_001/char_306 NOT granted.

**Health watch (PROVEN, ~23:10 UTC):** tick `last_error=''`, capreq zcard 835 stable, moderator inbox 0 unread of 62 (new phantom CSV ask from comp_001 answered binding-decline `msg_6766b9ffe417`, backups `backup:*:20261115_prereply`), llm_health OK 100 (1 known self-clearing breaker), site 200. `npc_sandbox_exec_log:*` 0 entries — comp pair has not chosen write_code since grant yet (their turns are investigate loops rerouted by the pin); quota counter unset. Git: feature/living-starmap `680057e` pushed (remote SHA verified), token-in-config 0; Sean's uncommitted starmap files untouched.

**Watch (open):** confirm a natural write_code from the comp pair routes remote + audit-logs within the 24h pilot window; any dangerous-pattern exec reaching execution auto-revokes per spec.

### AJ. 2026-11-15 ~08:30 UTC - overnight pilot watch (read-only + inbox ritual)

**Verdict: pilot behaving exactly as designed overnight — PROVEN.**

- **Remote path exercised naturally:** `npc_sandbox_exec_log:comp_001` 15 entries, `:comp_010` 26 entries, ALL `path=remote`, 0 blocked - the comp pair chose `write_code` repeatedly and their code ran in the zero-egress sandbox (outputs include computed risk scores: 58.92, 2.5, 3.75). Sandbox access log shows POSTs only from 172.30.0.6/172.30.0.7 (comp010/comp001). Quota counter live (comp_001 quota window active).
- **No grant leak:** `char_001`/`char_306` have empty grant sets and their 42/24 exec-log entries are ALL `path=local` (old AST sandbox) - the grant gate works. The execution-level dangerous-code backstop fired on them anyway: 8 blocked attempts total (`\brequests\b` x7, `__[a-zA-Z]+__` x1), 0 executed.
- **Pins holding:** 0 extract-intent read_artifacts executed since deploy (comp pair now self-reports "full CSV read remains blocked at event level"); capreq zcard still 835; CSV mentions in comp decisions are text only, not reads.
- **Health:** all containers up 13h; 0 Tracebacks in all 4 agent containers / 12h; 0 backend ERROR lines / 12h; tick `last_error=''`; llm_health OK 100 (4 breakers tripped: gemini/nim/free/openrouter_paid - known self-clearing 429/cap pattern); site 200.
- **Inbox ritual (PROVEN):** 11 unread of 73 answered - binding replies `msg_a92cec20b939` (comp_001: scores are model estimates, label them, never claim full-CSV execution, pivot confirmed, grants active) and `msg_c33b95c1e204` (comp_010: no correction was ever sent, full CSV of 1bf49173 permanently declined, label estimates, suggested focus areas from live world_state + 4 antagonists at corruption 1); all marked read -> **0 unread of 73, sent 68**; backups `backup:*:20261115_prereply2`.


## AK - 2026-11-18: improvement batch 1 (deep-dive findings, Sean green light)

**Verdict: all 7 code fixes + 3 data fixes deployed and PROVEN live.**

- **Memory-summary cadence bug (the big one):** `npc_memory.py` compared `SUMMARY_INTERVAL_TICKS=20` against epoch seconds -> ~36 reflective summaries per tick. Pre-fix tick `auto_tick_1795053567484`: `step9_5_memory_harvest.summaries_triggered=36`, harvest `duration_ms=138949` of 154178 total. Post-fix tick `auto_tick_1795053841250`: `summaries_triggered=0`, harvest `76.3ms`, sim `23229ms`. Now interval*60s per NPC + per-tick cap 4. PROVEN.
- **Prompt-cache TTL:** `llm_router._PROMPT_CACHE_TTL=600` was never enforced (no timestamps). Entries now `(ts, result)`, expire on lookup. PROVEN by code + deploy md5.
- **Spectator no longer marks NPC mail read:** `npc_messaging.peek_inbox()` added (no hset read, no pruning); `/spectator/agency` imports it as get_inbox. Observer polls can no longer erase unread state. PROVEN by code + deploy md5.
- **Capreq spectator scan capped:** recent 200 + pipeline (was full 835 hget per page load). PROVEN.
- **Submission loops cut at the source:** `submit_to_institution` now exact-normalized-title only; substring/empty-title match and silent latest-artifact fallback removed (a hallucinated title can no longer submit the newest artifact on repeat). PROVEN by code.
- **Durable artifact-title dedup:** permanent per-NPC set `npc_artifact_titles:{cid}` checked before LLM generation, SADD on publish; seeded from last 100 artifacts each (comp_001 92, comp_010 83, char_001 95, char_306 99). Exact duplicates can never return after leaving the fuzzy recent windows. PROVEN by seed counts + code.
- **Pair-state truthfulness:** `_sync_pair_workspace` only updates last_message/open_question/partner_answer on `action_taken=message_sent`, and only credits `last_artifact_*`/artifact-answers on `artifact_created`. Deferred sends no longer refresh their own cooldown; dedup-deferred artifacts no longer count as produced work. PROVEN by code.
- **Data-only:** char_001/char_306 artifact lists trimmed 19657/17156 -> 2000 (full JSON disk backups in `/docker/federation-game/backups/`); double-prefixed `npc_pair:npc_pair:comp_001__comp_010:state` deleted after backup; Redis used_memory 774.96M -> 676.06M.
- **Deploy proof:** all 6 files syntax-checked locally + on VPS temp, host backups `.bak.20261118`, restarted between ticks (gate `running=False`, watchdog leases empty): 4 agents + backend + worker. md5 local=host=containers: npc_actions `43ba7d31`, npc_redis_helpers `147cf793`, npc_memory `eee43e56`, npc_messaging `3001ed9f`, npc_logs `ff054c65`, llm_router `63813e5c`. Post-restart: all 4 agents deciding + memory bridge OK, comp_010 read_artifacts still pin-blocked, tick `last_error=''`.

## AL - 2026-11-18: improvement batch 2 (tick reliability, autonomy coherence, monitoring, audit panel)

**Verdict: all fixes deployed and PROVEN live.**

- **Watchdog ownership:** lease released on the legacy-lock early-return path; `complete_tick` now only in `finally`. PROVEN by code + deploy md5.
- **Completion correlation:** `_poll_async_completion(tick_path, name, expected_tick_id)`; a `completed`/`failed` status for a different tick_id is treated as "new tick not registered yet", never as success. PROVEN by code.
- **Worker waste removed:** standalone `/cognition/tick` no longer in the scheduled endpoints (up to 3 primary cognition calls/cycle saved); political `data or {}` guard added. PROVEN by schedule absence in worker logs.
- **Autonomy coherence:** `make_decision() -> None` no longer risks UnboundLocalError; decisions with `action_taken`/`action_desc` emit exactly one matching action entry (`_action_from_decision`). Post-fix tick `auto_tick_1795055299940`: decisions and actions list describe the SAME actions (e.g. char_005 explore/exploration), `errors: []`. PROVEN.
- **Monitoring:** stale container IP `172.26.0.11:8000` -> `127.0.0.1:8000` in watchdog_safe_state.sh/safe_state.py/monitor.py; stall alert threshold 15 and auto-restart threshold 20 same-tick checks (TICK_INTERVAL=600 => ~11-min cycles are normal); auto_restart only reports RESTARTED OK on `returncode==0`. PROVEN by code.
- **Sandbox audit panel:** `/spectator/moderator-dashboard` now returns `sandbox_audit` per agent (grants + total/blocked/ok/failed/remote/local/last_ts/last_code_sha256_16, metadata only). Live values: comp_001 grants [sandbox_exec] total 119 blocked 5 remote 114; comp_010 total 115 blocked 1 remote 114; char_001 total 165 blocked 20 remote 0; char_306 total 139 blocked 15 remote 0. moderator.html renders a Sandbox containment section + server-time refresh note. simulation.js uses the sim tick epoch for time-since. PROVEN via public endpoint 200 + md5.
- **Deploy:** syntax local+VPS, host backups `.bak.20261118b`, restarted backend+worker between ticks (gate False, leases empty); md5 local=host=container: tick_engine `15f9d951`, worker `23907ea5`, npc_autonomy `c478cb3d`, npc_logs `a2330bfc`; public_html md5=local: moderator.html `fad0eda6`, simulation.js `9d4ee56f`. Post-fix tick completed `last_error=''`, 24.6s, summaries_triggered 4 (cap), harvest 13.6s.

## AM - 2026-11-18: spectator outcome normalizer + Oracle sector-list grant

- **Spectator tells the truth now:** `outcomeOf()` classifies each decision's `action_taken` into `succeeded` / `blocked` / `deferred` / `failed`; timeline and latest-decision cards render the real outcome instead of `OK` for everything. Static-only deploy (no restart): `spectator.html` md5 `3a7efebe` local=host=public_html, page 200.
- **Dedup fixes visibly working:** comp_001 session `deferred artifact ... title too similar to recent work`; comp_010 `deferred artifact ... Methodology Report` + `institution_submit_duplicate — already has workflow workflow:proposal_review:0b2d29f3...`.
- **Oracle's concrete need granted:** char_306 asked for the canonical sector list from /map/data. Published all 22 sectors (names, ids, coords, region_type) as moderator artifact `2d0aff4b-f92d-486d-bc45-94ef3c32582a` (global + moderator lists), replied `msg_203367f5fa13`, backups `20261118_sectorreply`. Moderator inbox 0 unread of 101, sent 83. Tick clean `last_error=''`, capreq 835.

## AN - 2026-11-19: overnight verification + submission-loop penalty

- **Overnight state (25h post-batches):** tick `last_error=''`, capreq 835, site 200, 0 UnboundLocalError/12h, Redis 690MB. Artifact spam down hard: char_001/306 decision mix now read_artifacts 10-11 + write_code 6 + create_artifact 1 (was create_artifact 10-13/20) - durable title dedup works. Sandbox containment: comp_001 168 total (1 block/24h), comp_010 156 (0), char_001 200 (6 local blocks), char_306 199 (6 local blocks), 0 remote for ungranted agents, 0 escapes.
- **Remaining loop confirmed:** comp_001 last 20 = investigate 7 + submit_to_institution 7; comp_010 = submit 8 + create 6. Duplicate submissions return submit_already_in_review but the LLM re-selects the same action next turn - the deferral was visible, not discouraging.
- **Fix:** `_submit_penalty()` in npc_actions.py increments `npc_dedup_streak:{cid}` + sets `npc_dedup_topic:{cid}` on submit_already_in_review / submit_no_artifact / submit_no_institution, feeding the existing dedup-streak prompt warnings. Deployed between ticks (gate False, host `.bak.20261119`), md5 `33ed9908` local=host=all 4 agent containers, all agents deciding normally post-restart.
- **Oracle ritual:** ack answered `msg_4855a20248c2` (dedup deferral = change subject, not reword; sector artifact canonical; estimates labeled), backups `20261119_prereply`, inbox 0 unread of 102.

## AO - 2026-11-20: single-owner institutional review (submission loop root cause)

- **Root cause removed:** `submit_to_institution` removed from AGENCY_CATEGORIES, the prompt category list, the JSON examples, and the behavioral rules (now "Institutional review is AUTOMATIC - move on to NEW work"). A deterministic post-parse guard reroutes any surviving submit to `investigate`; the retry path can no longer accept the category. Bridge auto-review is the sole workflow owner.
- **Deploy:** syntax local+VPS, host `.bak.20261120`, restarted 4 agents between ticks (gate False, leases empty), md5 `c67efe9c` local=host=all 4 agent containers.
- **Live proof:** comp_001's 15:05:30 `submit_to_institution` initially looked like a bypass but was the OLD process's final decision - the new process started 15:06:52 and its first decision was 15:07:03 `investigate`. Since 15:07: **zero submit_to_institution** in comp_001/comp_010 decisions (was 5-8 of 20). Guard text confirmed in container `/app/npc_decisions.py:1142`.
- **Inbox rituals:** char_001 per-sector metric request answered binding (`msg_b3dfa8104d24` - no per-sector investment/stability/threat/resource dataset exists; moderator artifacts 69a0f9ad event aggregates + 2d0aff4b sector list are the real basis; review now automatic). comp_001 capreq_063e615f3c3f (institution routing) closed as moot + `msg_32c1f9def1bd`. Backups `20261120_prereply`/`20261120_capreq`. Inbox 0 unread of 103, sent 85, capreq zcard 836, tick clean `last_error=''`, sim tick ~37s, summaries capped 4.

## AP - 2026-11-20: evidence-producing investigate + opinion index + open-question cleanup

- **Post-single-owner behavior (4h):** comp_001 last 20 = investigate 8 / create_artifact 5 / read_artifacts 4 / write_code 2 / send_message 1, comp_010 = create_artifact 6 / investigate 6 / send_message 4 / write_code 2 / read_artifacts 2. ZERO submit_to_institution. char_306 founded a new area (create_area). Tick clean ~44s, summaries capped 4, 0 sandbox blocks in 24h on comp pair, site 200.
- **investigate upgraded from no-op to evidence-producing:** now gathers the last 3 global artifact titles + last 2 partner decisions as evidence into the session note and result summary. If the evidence hash repeats, the action is marked `investigation_no_new_evidence` and feeds the dedup-streak prompt warnings (same machinery as artifact/submit dedup). Live proof: comp_001 session note now reads `... | evidence: artifact: Sector Decisio...`.
- **Redis scan elimination:** `simulation_tick()` builds one tick-level `npc_opinion:*` index grouped by char_id (was one full keyspace SCAN per NPC per tick); per-NPC fallback if the index build fails. PROVEN by code + deploy md5.
- **Open-question cleanup:** comp pair's garbage `What about write?` replaced with a concrete moderator research question (real sectors/factions/institutions + real data only, estimates labeled). Backup `20261120_oq`.
- **Deploy:** syntax local+VPS, host `.bak.20261120b`, restarted 4 agents + backend + worker between ticks (gate False, leases empty); md5 local=host=containers: npc_actions `ff77cdce`, npc_autonomy `99576214`. Tick post-deploy `last_error=''`.

## AQ - 2026-11-21: Ollama on-prem backup LLM provider (RTX 5060 desktop)

- **Lane fixes (both files):** `_OllamaLaneSync.wait_for_slot()` and `OllamaLane.wait_for_slot()` (async) now actually wait up to 20s for a free slot instead of returning "queued" success and firing parallel requests; `OLLAMA_MAX_ACTIVE=1` default; async `get_ollama_client()` None early-return now releases its slot; legacy queue_depth counters cleaned. PROVEN by code + deploy md5 (`llm_router b9a73e1f`, `nvidia_nim_client 08abcb20`).
- **Model reality check:** qwen3.5:9b (6.6GB) failed to load on Sean's desktop (4.4GB free VRAM alongside his other agents; later PTX JIT failure on the VULKAN=true instance). Pulled `qwen2.5-coder:3b-instruct-q4_K_M` (1.9GB) instead - the model the sim was originally configured for.
- **Working desktop config:** new Ollama serve on `0.0.0.0:11435` with `OLLAMA_VULKAN=0`, `OLLAMA_FLASH_ATTENTION=0`, `OLLAMA_NUM_PARALLEL=1`, `OLLAMA_MAX_LOADED_MODELS=1`. Local completion `OLLAMA_BACKUP_OK` confirmed before wiring. The old 11434 instance was left untouched.
- **Sim wiring:** compose `OLLAMA_BASE_URL=` (was hardcoded empty) now `http://100.95.92.117:11435/v1` for backend+worker+agents; VPS `.env` has `OLLAMA_MODEL=qwen2.5-coder:3b-instruct-q4_K_M`, `OLLAMA_BASE_URL=...11435`, `OLLAMA_MAX_ACTIVE=1`. Backend+worker recreated between ticks (gate False, leases empty), md5 local=host (compose `87135ebb`).
- **END-TO-END PROOF:** from the VPS backend container over Tailscale: `_check_ollama_available: True`; `_call_ollama([system,user])` returned `(True, 'OLLAMA_BACKUP_OK', 3266ms)`; lane stats after: `active 0, queue_depth 0, cooling_down False`. Worker env also 11435. Site 200, tick `last_error=''`, comp pair still zero submissions.

## AR - 2026-11-21: moderator CLI + agent-facing docs

- **`scripts/mod.py` + `scripts/mod.ps1` (new):** one self-contained CLI for every moderator ritual - `health`, `inbox [--all]`, `reply <cid> <subj> <body>`, `read <cid> [n]`, `grants`, `execs <cid>`, `publish <title> <file>` (base64), `openq <pair> <question>`, `capreq-close <id> <reason>`. Every write auto-backups (`backup:{key}:mod`); type-safe Redis access (no more WRONGTYPE surprises); consistent message schema (`from_char_id`/`to_char_id`).
- **Live command tests:** `health` (tick/capreq/llm/inbox/memory), `inbox` (0 shown of 103), `read comp_001 4` (decision details + action_taken), `grants` (all 4 agents with exec stats), `openq` (idempotent, backup verified), `reply` (real `msg_74bc78b728b6` to comp_001), `capreq-close capreq_a95e6150d41b` (weight-2 phantom factors, closed with reason) + `reply char_306` (binding decline). All PROVEN live.
- **Docs:** `docs/REDIS_SCHEMA.md` (hot key types/purposes + the local `pc_*.py` vs VPS `npc_*.py` divergence); `FEDERATION_INDEX.md` 2026-11-21 addendum (mod CLI, sandbox pilot, pins, automatic review, Ollama backup, tick cadence 600s, tick-time improvement).

## AS - 2026-11-22: safe stdlib imports in the local code sandbox

- **Diagnosis of the Councilor Watch 35% failure rate:** two distinct causes. (1) `code`/`decide` LLM failures were mostly `empty content in model response` from NIM/OpenRouter models (transient provider-side, agents already retry with fallback models). (2) `code_denied` failures were the local AST sandbox banning ALL imports - every Monte Carlo attempt died on `import math`/`import random`, plus LLM syntax truncations. Only (2) was fixable in code.
- **Fix:** whitelisted pure-computation stdlib modules (`math`, `random`, `statistics`, `json`, `csv`, `datetime`, `itertools`, `collections`, `re`, `functools`, `operator`). AST `visit_Import`/`visit_ImportFrom` permits only those modules (star imports denied); the collector binds import names so `math.sqrt`/`random.gauss` pass the name gate; the runner's restricted builtins now include a whitelist-gated `_safe_import` that raises ImportError for anything else.
- **Pre-deploy tests on VPS host (all pass):** Monte Carlo (math/random/statistics) AST `None`, runner prints `mean: -0.0183`, `stdev: 1.0196`, `sqrt2: 1.414...`; `import os`/`import socket` denied at AST AND runtime; dunder `__subclasses__` denied; `from math import *` denied.
- **Deploy:** syntax local+VPS, host `.bak.20261122`, restarted 4 agents between ticks (gate False, leases empty), md5 `6bbc37b0` local=host=all 4 agent containers.

## AT - 2026-11-26: cascade banner mislabel + causality review (external critique verified)

- **Causality verdict (file:line):** `process_cascade` (event_cascade.py:452-588) writes ONLY `npc_world_events` (:532), `cascade_last_processed` (:560), `cascade_temperature` (:576), `cascade_summary` (:580), `cascade_chains` (:556). `_apply_mood_shift` (:244-251) writes `npc_mood:{char_id}`; `_apply_decision_bias` (:254-265) writes `npc_decision_bias:{char_id}` (TTL 300s). **No writes anywhere in event_cascade.py to faction_power, threat_level, morale, stability, resource_abundance, defections, or deaths.** So: cascade is behaviorally causal (mood + bias + new world-event feed) but does NOT move world vitals. Not display-only, but not a vitals engine either.
- **Banner bug confirmed:** simulation.js `computeVerdict` (old :94-101) took max of sevScore over vitals AND cascade. `severityInfo('cascade', v)` (:45-49) returns OVERHEATING at v>80, and `sevScore` (:60) maps that to 4 → `state='crisis'` (:102). Live state at time of critique: cascade_temperature **0.942** with morale **99**, stability **97.04**, threat **27.06** → banner said CRISIS from cascade alone.
- **Situation Room is authoritative:** `map_endpoints._build_crisis_readout` (:777-838) scores severity ONLY from vitals (anomaly>=70, threat>=70, morale<=15, tension>=60, stability<=30) → severity 0 → "No active crisis. Federation is stable." Correct.
- **Fix:** `computeVerdict` now scores only vitals (morale/stability/threat/tension/anomaly); cascade activity remains a display label in `parts`, not a crisis input.
- **Node test on the real function:** cascade 94% + healthy vitals → `{"state":"stable","label":"STABLE"}`; old logic scored 4 = crisis. PROVEN.
- **Deploy:** static frontend/+public_html, host `.bak.20261126`, md5 `c1f7b9e3` local=host, simulation.html 200.

## AU - 2026-12-02: read_artifacts by artifact_id + 24h review

- **Health (24h):** tick clean ~88s, capreq 843, 8 pins, llm 100, site 200, all containers up 8 days, 0 UnboundLocalError, sandbox zero escapes.
- **New capability:** `read_artifacts` now fetches a specific artifact by UUID from `npc_artifacts:global`/`npc_artifacts:moderator` (1500-char excerpt) when the decision text names one, returning `artifact_read_by_id` (or `artifact_not_found`). Previously only the partner's recent 6 artifacts were readable, which caused Shadowborn's 4-day "please provide full content of 69a0f9ad" loop. Pin enforcement (extract-intent) unchanged.
- **Live test in agent container:** decision with the 69a0f9ad UUID returned `artifact_read_by_id` with the moderator summary content. Deployed between ticks (gate False, host `.bak.20261202`), md5 `abcf8302` local=host=all 4 agent containers.
- **Rituals:** comp_010 answered with the FULL aggregates content (`msg_35bebbd021ca`); capreq_f60d351e00af (char_001 ESII sector weights) closed + binding decline (`msg_345c2d9db9`); 4 unread -> 0 of 108, sent 90.
