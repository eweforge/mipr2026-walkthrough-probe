# Surfacing Stress Subtypes through Cognitive-Variation-Conditioned Agentic LLM Co-Ideation

### Research instrument and behavioral log data for the MIPR 2026 paper

**Siao-Rou Jheng, Ya-Chen Chang, Teng-Wen Chang** — National Yunlin University of
Science and Technology, Douliu, Taiwan

*A Walkthrough Probe of Behavioral Trajectories* · IEEE MIPR 2026 · DOI: [10.1109/MIPR70517.2026.00073](https://doi.org/10.1109/MIPR70517.2026.00073)

[繁體中文說明](README.zh-TW.md)

---

## What this is

The Phase 1 walkthrough instrument described in §III of the paper, together with the
raw behavioral logs underlying observations O-01–O-07 in §IV, and scripts that
re-derive the paper's coverage figures from those logs.

The paper proposes a behavior-log-based stress recognition framework: an eight-state,
fourteen-transition FSM encoding four behavior-anchored stress subtypes, driven by
keystroke, pause, and modality-shift signals rather than physiological sensing. This
package contains the running instrument, not a reimplementation of it.

**Scope**: tooling and data only. The paper itself, its LaTeX source, and its figures
are not bundled — obtain them through the publication venue. The
[paper → code map](#paper--code-map) below connects the two.

**Version**: the code is pinned to the snapshot as submitted (2026-05-21). Development
continued afterwards for Phase 2 deployment, changing some parameters away from what
Table II reports. Those changes are disclosed in
[CHANGES_SINCE_PAPER.md](CHANGES_SINCE_PAPER.md).

This package is self-contained: it carries no version-control history and needs no
access to any online repository to verify in full.

---

## Runtime environment

Phase 1 walkthroughs ran entirely on a single local machine. This snapshot contains no
hosted deployment — no container image, no cloud service, no database. That is a
property of the Phase 1 design rather than an omission: the four runs were enacted
in-session by the researcher, with all data written to the local filesystem.

| Layer | Implementation |
|---|---|
| FSM observer, event capture, logging | Python 3.10+, standard library plus PyYAML |
| Backend | FastAPI + uvicorn, WebSocket to the browser, bound to localhost |
| Frontend | React 18 + TypeScript, built with Vite; framer-motion for transitions |
| LLM (Wizard and Interviewer) | Local Ollama serving `qwen2.5:14b-instruct-q4_K_M` |
| Output post-processing | `opencc-python-reimplemented` (s2twp, Taiwan localization) |
| Keystroke capture | `pynput` |
| Storage | Local filesystem — CSV and JSONL under `runs/` |

Hosted deployment — container image, managed Postgres, remote participant sessions —
belongs to Phase 2 and is deliberately absent here. See
[CHANGES_SINCE_PAPER.md](CHANGES_SINCE_PAPER.md).

---

## Quick verification

Requires Python 3.10+. Neither script needs an LLM endpoint or network access — both
read the shipped logs and recompute the paper's numbers offline.

```bash
cd walkthrough_protocol
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

python verify_rq2.py                  # RQ2 three standards → runs/rq2_verification_aggregate.md
python audit_missing_transitions.py   # LCS audit           → attribution of unfired transitions
```

**`verify_rq2.py`** recomputes transition coverage and observation-column completeness
directly from the logs. A generated report ships in
`runs/rq2_verification_aggregate.md`.

**`audit_missing_transitions.py`** separates, for each transition that never fired,
"the behavior occurred but the FSM missed it" from "the behavior did not occur" — the
automated part of the Logic Correction Sheet described in §III.

**The walkthrough web UI** can be run end-to-end, and does require an LLM endpoint:

```bash
cd frontend && npm install && npm run dev   # frontend
python run_walkthrough_web.py               # backend, separate terminal
```

The snapshot targets a local Ollama serving `qwen2.5:14b-instruct-q4_K_M`.

### Reading the coverage numbers

`verify_rq2.py` reports **lower** coverage than Figure 2, and the two are consistent.
The script counts only **strict automatic FSM firing**, per persona. Figure 2's
"12/14 documented, 2/14 unobserved" is strict 6/14 **plus** researcher-annotated 6/14,
combined across P01 and P02.

The script's combined strict coverage — **6/14, specifically #1, #2, #4, #5, #13, #14** —
matches the manual cell-level reading in `runs/_pdf_source.md` §8.2 transition for
transition. The paper's strict baseline is therefore independently recomputable from
this package; the annotated tier is layered on top of it, evidenced by behavioral
signature × interview cognitive recall triangulation in `runs/p01_review/` and
`runs/p02_review/`.

The two genuinely unobserved transitions are #7 FRUSTRATION→REJECTION and
#10 REJECTION→FAILURE (E007b), consistent with §IV-A.

---

## Paper → code map

| Paper element | Where it lives |
|---|---|
| Fig. 1 System architecture | `harness/main.py`, `harness/web/server.py`, `harness/web/walkthrough_session.py` |
| Fig. 2 Eight-state, fourteen-transition FSM | `harness/fsm_observer.py` — `FSMState` (L23–31), `CANONICAL_TRANSITIONS` (L37–52) |
| Table I Persona construction rules | `walkthrough_protocol_design_2026-05-18.md` |
| **Table II A. LLM reproducibility lock** | `harness/config/reproducibility_lock.yaml` |
| **Table II B. Eight puzzle variables** | `harness/config/puzzle_vars_default.yaml` L4–13 |
| **Table II C. Wizard rate-limiting** | `harness/config/puzzle_vars_default.yaml` L16–17 |
| **Table II D. Additional thresholds** | `harness/config/puzzle_vars_default.yaml` L32–47 |
| Table III Event taxonomy E001–E007 | `harness/event_capture.py`, `harness/fsm_observer.py` |
| §III Wizard / Interviewer / Recorder roles | `harness/llm_wizard.py`, `harness/llm_interviewer.py`, `harness/logger.py` |
| §III Dual-format logging (CSV + JSONL) | `harness/logger.py` |
| §III Logic Correction Sheet | `runs/_pdf_source.md`, `audit_missing_transitions.py` |
| §IV Evidence for O-01–O-07 | `runs/run_P0{1,2}_{baseline,intervention}_2026-05-19/` |
| §IV Researcher annotation (triangulation stream) | `runs/p01_review/`, `runs/p02_review/` |
| Fig. 3 Walkthrough trajectories | Plotted from event timestamps in `runs/*/walkthrough_log.jsonl`; the figure was hand-drawn in drawio, so no plotting script exists |

**Table II was verified cell by cell against `harness/config/` at packaging time: every
value matches.** This covers model (`qwen2.5:14b-instruct`), temperature (0), seed (42),
top_p / top_k / num_predict (1.0 / 1 / 150), post-processing (OpenCC), prompt version
(v1.0), the eight puzzle variables, wizard rate-limiting, and the four additional
thresholds.

---

## Layout

```
├── README.md                          this file
├── README.zh-TW.md                    Traditional Chinese version
├── CHANGES_SINCE_PAPER.md             what changed in the code after submission
├── CITATION.cff                       how to cite (GitHub "Cite this repository")
└── walkthrough_protocol/              relative paths preserved — runs as-is
    ├── harness/                       the instrument
    │   ├── fsm_observer.py            eight-state FSM (Fig. 2)
    │   ├── event_capture.py           event capture (E001–E007)
    │   ├── llm_wizard.py              wizard intervention generation
    │   ├── llm_interviewer.py         post-walkthrough interview
    │   ├── logger.py                  dual-format logging (CSV + JSONL)
    │   ├── task_interface.py          task interface
    │   ├── web/                       WebSocket server and session management
    │   └── config/                    every parameter in Table II
    ├── frontend/                      walkthrough web UI (React + TypeScript)
    ├── runs/                          four walkthrough runs: raw logs + annotated review
    ├── verify_rq2.py                  RQ2 three-standard verification
    ├── audit_missing_transitions.py   LCS audit
    └── *.md                           protocol and implementation design documents
```

Design documents under `walkthrough_protocol/` and the interview transcripts in
`runs/` are in Traditional Chinese, the language the walkthroughs were conducted in.
Transcripts are kept unmodified as primary data.

---

## Data

The four directories under `runs/` are the complete evidence base for §IV:

| Run | Files | Content |
|---|---|---|
| `run_P01_baseline_2026-05-19` | CSV + JSONL | P01 baseline (456 s, Fig. 3 top) |
| `run_P01_intervention_2026-05-19` | CSV + JSONL + wizard audit | P01 intervention condition |
| `run_P02_baseline_2026-05-19` | CSV + JSONL | P02 baseline (21 min / 40 commits) |
| `run_P02_intervention_2026-05-19` | CSV + JSONL + wizard audit | P02 intervention condition (858 s, Fig. 3 bottom) |

Each run also carries `llm_interviewer_audit.jsonl`, a per-question audit trail of the
interviewer's LLM calls.

---

## Ethics, de-identification, and data protection

**Nature of the walkthroughs.** All four runs were enacted by the researcher performing
the P01 and P02 personas, a limitation the paper states in §III and §V-A (N=2,
single-designer enactment). The behavioral logs and interview responses in `runs/` are
therefore self-recorded by a listed author and involve no third-party participants.
Data collection followed institutional review procedures with informed consent and
pseudonymization.

**Why a package rather than an open repository.** The development version-control
history contains identifying information about Phase 2 participants in its commit
messages and diffs. Such history cannot be reliably recalled once distributed, since
existing local clones are unaffected by later history rewriting. The development
repository therefore stays private, and this package — file contents only, no revision
history — is the artifact released instead.

**De-identification audit.** Every file in the package was checked after assembly. No
version-control directories or config files, no credential files, no key-shaped
strings, no Phase 2 participant names or codes, no email addresses, and no
person-referring terms were found. All 27 interview responses were reviewed
individually: each was answered by the researcher and none names another person. The
only name present is the account identifier of a listed author (e.g. the `locked_by`
field in `reproducibility_lock.yaml`), retained as part of the version-lock audit trail.

**Not included.** Screen recordings of the four runs (~900 MB) contain identifiable
imagery and remain local; the behavioral determinations for O-01–O-07 are derivable
from the CSV/JSONL logs alone. Phase 2 participant data is excluded as outside this
paper's evidence base and subject to participant privacy.

---

## License and attribution

The code and data are released for peer review and academic reproduction. Please cite
the paper:

> Jheng, S.-R., Chang, Y.-C., & Chang, T.-W. (2026). Surfacing stress subtypes through cognitive-variation-conditioned agentic LLM co-ideation: A walkthrough probe of behavioral trajectories. In *2026 IEEE International Conference on Multimedia Information Processing and Retrieval (MIPR)*. IEEE. https://doi.org/10.1109/MIPR70517.2026.00073

GitHub's **Cite this repository** button (from `CITATION.cff`) gives the same reference
in APA and BibTeX.

The six walkthrough stimulus images in
`walkthrough_protocol/frontend/public/ref-images/` are sourced from Pexels and
Unsplash under the Pexels License and the Unsplash License, both of which permit
redistribution without required attribution. Per-file provenance is recorded in that
directory's `README.md`.
