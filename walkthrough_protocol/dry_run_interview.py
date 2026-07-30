"""Dry-run interview question rendering for SC02-EC production prompt.

目的:驗 question bank 的 placeholder substitution + condition filter 對
SC02-EC 主題的最終 phrasing 是否自然。不打 Ollama,只 render 題目文字。

用法:
    .venv/bin/python dry_run_interview.py [--condition intervention]
"""
import argparse
import json
import time
from pathlib import Path

from harness.llm_interviewer import LLMInterviewer

BASE = Path(__file__).parent
CONFIG_DIR = BASE / "harness" / "config"

# ─── Fake SC02-EC session snapshot ─────────────────────────────────────────
# 模擬一場 P02 intervention run:寫了 5 個訊號、Phase 2 挑 3 個、
# 切換過 modality、開過 reference、被介入過 1 次、出現 1 次 stuck episode
NOW_MS = int(time.time() * 1000)
T0 = NOW_MS - 50 * 60 * 1000  # 50 分鐘前

FAKE_SC02_SNAPSHOT = {
    "run_id": "dryrun_sc02ec_2026-05-19",
    "persona": "P02",
    "condition": "intervention",
    "n_signals": 5,
    "event_count": 142,
    "session_started_at_ms": T0,
    "modality_switches": [
        {"from": "text", "to": "diagram", "timestamp_ms": T0 + 15 * 60 * 1000},
    ],
    "reference_opens": [
        {"ref_type": "text_doc", "timestamp_ms": T0 + 8 * 60 * 1000},
        {"ref_type": "image", "timestamp_ms": T0 + 22 * 60 * 1000},
    ],
    "interventions": [
        {
            "id": "int_1",
            "text": "你已經想到視訊背景跟通知頻率,也許從 ambient 而非 visible 角度看,還有什麼?",
            "modality": "text",
            "timestamp_ms": T0 + 28 * 60 * 1000,
        },
    ],
    "stuck_episodes": [
        {"timestamp_ms": T0 + 33 * 60 * 1000, "duration_ms": 18_000},
    ],
    "phase2_transition_ts": T0 + 35 * 60 * 1000,
    "notes": [
        {"id": "n1", "text": "自然光照度", "deleted": False, "selected": True, "createdAt": T0 + 2 * 60 * 1000},
        {"id": "n2", "text": "背景音強度", "deleted": False, "selected": True, "createdAt": T0 + 5 * 60 * 1000},
        {"id": "n3", "text": "視訊背景人臉密度", "deleted": False, "selected": False, "createdAt": T0 + 10 * 60 * 1000},
        {"id": "n4", "text": "通知頻率", "deleted": False, "selected": True, "createdAt": T0 + 18 * 60 * 1000},
        {"id": "n5", "text": "室溫", "deleted": False, "selected": False, "createdAt": T0 + 25 * 60 * 1000},
    ],
    "phase2_selections": [
        {"id": "n2", "text": "背景音強度"},
        {"id": "n1", "text": "自然光照度"},
        {"id": "n4", "text": "通知頻率"},
    ],
    "stroke_counts": {"text": 0, "sketch": 0, "diagram": 14},
}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--condition",
        choices=["baseline", "intervention"],
        default="intervention",
        help="Which question set to render (baseline = 7 Q, intervention = 7 + 3 Q)",
    )
    args = parser.parse_args()

    audit_dir = BASE / "runs" / "_dryrun_interview"
    audit_dir.mkdir(parents=True, exist_ok=True)

    interviewer = LLMInterviewer(
        config_dir=CONFIG_DIR,
        audit_path=audit_dir / "audit.jsonl",
        condition=args.condition,
        session_snapshot=FAKE_SC02_SNAPSHOT,
    )

    print("=" * 72)
    print(f"SC02-EC DRY-RUN · condition={args.condition} · {len(interviewer.question_order)} 題")
    print("=" * 72)
    print()
    print("Fake snapshot:")
    print(f"  Persona      : {FAKE_SC02_SNAPSHOT['persona']}")
    print(f"  Notes (5)    : {'、'.join(n['text'] for n in FAKE_SC02_SNAPSHOT['notes'])}")
    print(f"  Phase 2 picks: {'、'.join(p['text'] for p in FAKE_SC02_SNAPSHOT['phase2_selections'])}")
    print(f"  Modalities   : text → diagram")
    print(f"  References   : text_doc, image (open 2 次)")
    print(f"  Interventions: 1 次 (T+28 min)")
    print(f"  Stuck eps    : 1 次 (T+33 min, 18s)")
    print()
    print("─" * 72)
    print()

    for idx, qid in enumerate(interviewer.question_order, 1):
        q = interviewer.questions[qid]
        cond = q.get("condition", "(無 condition,一定問)")
        print(f"[{idx}] {qid}    cond: {cond}")
        print(f"    Q  : {q['main']}")
        if "probe_1" in q:
            print(f"    P1 : {q['probe_1']}")
        if "probe_2" in q:
            print(f"    P2 : {q['probe_2']}")
        print()

    print("─" * 72)
    print(f"Audit log: {audit_dir / 'audit.jsonl'}")
    print()
    print("讀過所有題目,把 phrasing 不自然 / 用詞怪 / 跟 SC02-EC context 對不上的回我。")


if __name__ == "__main__":
    main()
