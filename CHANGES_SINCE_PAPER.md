# Changes to the code after submission

[繁體中文版](CHANGES_SINCE_PAPER.zh-TW.md)

The code in this package is pinned to the state in which it was submitted
(2026-05-21). Development continued afterwards — 34 further revisions through
2026-07-13 — mostly to support Phase 2 remote deployment.

This package ships file contents without revision history. This document exists so
that absence costs a reader nothing: it discloses what changed after submission and,
specifically, which of those changes moved the code away from what Table II reports,
so the reader can judge whether any of it bears on the paper's claims.

---

## 1. Unchanged: everything the paper's claims rest on

Verified by diff against the current development head:

- **FSM definition** — the `FSMState` eight-state enumeration and the
  `CANONICAL_TRANSITIONS` fourteen transitions are byte-identical
  (`fsm_observer.py` L20–66). The taxonomy in Figure 2 was never revised.
- **The eight puzzle variables** (Table II B) — `hint_delay_ms`,
  `hesitation_threshold_ms`, `reference_browse_threshold_count`,
  `frustration_repeat_threshold`, `ai_intervention_enabled`,
  `intervention_timing_phase`, `intervention_modality`,
  `intervention_acceptance_threshold` — all values unchanged.
- **Wizard rate-limiting** (Table II C) — `max_interventions_per_run: 3`,
  `intervention_cooldown_minutes: 5` — unchanged.
- **Raw walkthrough logs** — the CSV/JSONL files under `runs/` have not been modified
  since they were written on 2026-05-19.

---

## 2. Changed, and now inconsistent with Table II

### 2.1 LLM provider migration (2026-06-05)

| `reproducibility_lock.yaml` | This snapshot (= Table II) | Current development head |
|---|---|---|
| `model` | `qwen2.5:14b-instruct-q4_K_M` (local Ollama) | `llama-3.3-70b-versatile` (Groq API) |
| `num_predict` / `max_tokens` | `num_predict: 150` | `max_tokens: 150` |
| `top_k` | `1` | removed |
| `temperature` / `seed` / `top_p` | `0` / `42` / `1.0` | unchanged |
| `prompt_version` | `v1.0` | `v1.1` |
| `smoke_test_pass` | `true` (validated for qwen2.5:14b) | `NEEDS_REVALIDATION` |

**Why.** Phase 2 requires unattended remote deployment. Local Ollama was not viable —
a 14B model swaps on 16 GB — so inference moved to a hosted API.

**Bearing on the paper: none.** The four walkthroughs reported in §IV ran on
2026-05-19 under exactly the configuration in this snapshot. The current head marks
its own smoke test as `NEEDS_REVALIDATION` for the new model, which has not been
re-run.

### 2.2 Shortened FAILURE detection window (2026-06-05)

| `puzzle_vars_default.yaml` | This snapshot (= Table II D) | Current development head |
|---|---|---|
| `failure_window_review_seconds` | `300` | `180` |

**Why**, per the changelog entry: a five-minute detection window is slow relative to a
45-minute task; three minutes still yields enough samples to identify a stuck episode
while intervening more promptly.

**Bearing on the paper: none.** The 300 recorded in Table II was the value in force
during the walkthroughs. The change is itself an instance of the threshold sensitivity
adjustment anticipated in §V-A.

---

## 3. Other additions, none bearing on the paper's claims

- **Disconnection recovery** (2026-07) — `FSMObserver.shift_time()` was added so that
  offline gaps are excluded from dwell and hesitation windows, alongside fixes for
  notes lost on reconnect and an interview that could stall on Q1. All of it serves
  Phase 2 remote participation; Phase 1 walkthroughs were conducted locally and
  in-session, where the situation does not arise.
- **Supabase persistence** (`harness/supabase_client.py`) — multi-session data
  collection for Phase 2.
- **Mobile UI, participant-code flow, persona self-report modal, `browser_tracker.js`**
  — Phase 2 web platform features.
- `ai_participant.py`, `interview_driver.py`, `dump_supabase.py`,
  `regenerate_intervention.py` — Phase 2 operational scripts, not included.

---

## 4. Reproducing the paper's conditions

Use `walkthrough_protocol/` in this package directly. It is the complete file tree of
the submitted revision; no repository access is needed.

Omitted from the snapshot: `.env` (credentials), `.venv/` and `node_modules/`
(dependencies, rebuilt from `requirements.txt` and `package.json`), and the `tests/`
directory. One script differs — `verify_rq2.py`, whose report formatting was corrected
without affecting any pass/fail determination (see the README).

Run instructions are in the README under *Quick verification*.
