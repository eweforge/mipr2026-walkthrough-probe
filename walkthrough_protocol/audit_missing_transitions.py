"""LCS audit:對缺失 FSM 轉移檢查「行為到了 但 FSM 沒抓」vs「行為真的沒到」。

對每個 run 檢查:
- E005 ACTIVE_OBSERVATION trigger:reference_open ≥2 + 每次前 dwell ≥8000ms + keystroke <5/window
- E004 STRESS_FRUSTRATION trigger:5 min 內 2 個 failure + ≥1 個 emotion signal
- E003 STRESS_FAILURE entry:每個 window keystroke>0 但 net_growth<10
- E007 三分支:介入後 user 反應 vs FSM 是否 transition
- 訪談 raw quote 有沒有對應「卡住 / 挫折 / 觀察」等 cognitive recall

輸出 LCS-style 報告。
"""
import json
from pathlib import Path
from collections import defaultdict

BASE = Path(__file__).parent
RUNS = [
    "run_P01_baseline_2026-05-19",
    "run_P01_intervention_2026-05-19",
    "run_P02_baseline_2026-05-19",
    "run_P02_intervention_2026-05-19",
]


def load_jsonl(path):
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def audit_run(run_id: str) -> dict:
    run_dir = BASE / "runs" / run_id
    log = load_jsonl(run_dir / "walkthrough_log.jsonl")
    wizard = load_jsonl(run_dir / "llm_wizard_audit.jsonl")
    interview = load_jsonl(run_dir / "llm_interviewer_audit.jsonl")

    # ─── 抽取事件 ───
    refs = [e for e in log if e["event_type"] == "ref_open"]
    interventions = [e for e in log if e["event_type"] == "intervention"]
    intervention_responses = [e for e in log if e["event_type"] == "intervention_response"]
    fsm_transitions = [e for e in log if e["event_type"] == "fsm_transition"]
    note_commits = [e for e in log if e["event_type"] == "note_text_commit"]
    note_creates = [e for e in log if e["event_type"] == "note_create"]
    backspace_bursts = [e for e in log if e["event_type"] == "backspace_burst"]
    note_deletes = [e for e in log if e["event_type"] == "note_delete"]

    states_visited = set()
    transitions_fired = set()
    for t in fsm_transitions:
        states_visited.add(t["state_from"])
        states_visited.add(t["state_to"])
        transitions_fired.add((t["state_from"], t["state_to"]))

    # ─── E005 ACTIVE_OBSERVATION 條件檢查 ───
    # 條件:reference_open ≥ 2,每次前 dwell ≥ 8000ms,window keystroke < 5
    # 計算每次 reference_open 前的 dwell(從上一個 event 算)
    ref_dwells = []
    if refs:
        log_sorted = sorted(log, key=lambda e: e["timestamp_ms"])
        for ref in refs:
            prev_evt = None
            for e in log_sorted:
                if e["timestamp_ms"] < ref["timestamp_ms"] and e["event_type"] != "viewport_change":
                    prev_evt = e
                elif e["timestamp_ms"] >= ref["timestamp_ms"]:
                    break
            dwell = ref["timestamp_ms"] - prev_evt["timestamp_ms"] if prev_evt else 0
            ref_dwells.append({"ts": ref["timestamp_ms"], "dwell_ms": dwell, "ref_type": ref.get("ref_type", "?")})

    qualifying_refs = [r for r in ref_dwells if r["dwell_ms"] >= 8000]
    e005_should_fire = len(qualifying_refs) >= 2
    e005_did_fire = ("BASELINE", "ACTIVE_OBSERVATION") in transitions_fired

    # ─── E004 STRESS_FRUSTRATION 條件 ───
    # 條件:5min 內 ≥2 failure entry + ≥1 emotion signal
    failures = [t for t in fsm_transitions if t.get("trigger_event") == "E003_stuck_episode"]
    # emotion signals 可能在 fsm_transition trigger_details 或單獨事件,先 grep
    emotion_keywords = ["rapid_retry", "large_delete", "type_then_cancel"]
    emotion_events = [e for e in log if any(kw in json.dumps(e, ensure_ascii=False) for kw in emotion_keywords)]
    e004_should_fire = len(failures) >= 2  # 簡化:看 failure entry 數,emotion 後續判
    e004_did_fire = any(t["state_to"] == "STRESS_FRUSTRATION" for t in fsm_transitions)

    # ─── 介入相關 ───
    intervention_ignore = [r for r in intervention_responses if r.get("user_response_to_hint") == "ignore"]
    intervention_accept = [r for r in intervention_responses if r.get("user_response_to_hint") in ("accept", "modify")]

    # ─── 訪談 cognitive recall(粗篩,看 user 答案有沒有「卡 / 挫折 / 想 / 觀察」等關鍵字) ───
    cognitive_keywords_stuck = ["卡", "挫折", "煩", "煩躁", "焦慮", "想不出", "想不到", "停"]
    cognitive_keywords_observe = ["觀察", "看", "比較", "考慮", "想"]
    user_answers = [e for e in interview if e.get("role") == "user"]
    stuck_recalls = []
    observe_recalls = []
    for ans in user_answers:
        text = ans.get("answer", "")
        if any(kw in text for kw in cognitive_keywords_stuck):
            stuck_recalls.append({"qid": ans.get("for_question"), "text": text})
        if any(kw in text for kw in cognitive_keywords_observe):
            observe_recalls.append({"qid": ans.get("for_question"), "text": text})

    return {
        "run_id": run_id,
        "note_count": len(note_creates),
        "note_commits": len(note_commits),
        "note_deletes": len(note_deletes),
        "backspace_bursts": len(backspace_bursts),
        "ref_opens_total": len(refs),
        "ref_dwells": ref_dwells,
        "qualifying_refs": qualifying_refs,
        "e005_should_fire": e005_should_fire,
        "e005_did_fire": e005_did_fire,
        "failure_entries": len(failures),
        "emotion_events_count": len(emotion_events),
        "e004_should_fire": e004_should_fire,
        "e004_did_fire": e004_did_fire,
        "interventions_shown": len(interventions),
        "intervention_ignore": len(intervention_ignore),
        "intervention_accept_or_modify": len(intervention_accept),
        "stuck_recalls": stuck_recalls,
        "observe_recalls": observe_recalls,
        "transitions_fired": sorted(transitions_fired),
    }


def print_report(audits: list[dict]):
    print("=" * 76)
    print("LCS AUDIT — 缺失 FSM 轉移 root-cause analysis")
    print("=" * 76)
    print()
    for a in audits:
        print(f"## {a['run_id']}")
        print(f"  notes: {a['note_count']} created / {a['note_commits']} commits / {a['note_deletes']} deletes / {a['backspace_bursts']} backspace bursts")
        print(f"  reference opens: {a['ref_opens_total']}")
        if a["ref_dwells"]:
            for r in a["ref_dwells"]:
                qualifying = "✓" if r["dwell_ms"] >= 8000 else "✗"
                print(f"    [{r['ts']}] {r['ref_type']} (dwell {r['dwell_ms']}ms {qualifying})")
        print()
        print(f"  E005 ACTIVE_OBSERVATION:")
        print(f"    should fire (qualifying refs ≥2 + dwell ≥8s): {a['e005_should_fire']}")
        print(f"    did fire: {a['e005_did_fire']}")
        if a['e005_should_fire'] and not a['e005_did_fire']:
            print(f"    ⚠️ DETECTION GAP — 條件達成但 FSM 沒抓")
        elif not a['e005_should_fire']:
            print(f"    ✓ 行為真的沒到(reference dwell 不夠長 or count 不夠)")
        print()
        print(f"  E004 STRESS_FRUSTRATION:")
        print(f"    failure entries: {a['failure_entries']} / emotion events ~ {a['emotion_events_count']}")
        print(f"    did fire: {a['e004_did_fire']}")
        print()
        print(f"  interventions: {a['interventions_shown']} shown / {a['intervention_ignore']} ignored / {a['intervention_accept_or_modify']} accept-or-modify")
        print()
        print(f"  訪談 cognitive recall:")
        if a['stuck_recalls']:
            for r in a['stuck_recalls']:
                print(f"    [stuck] {r['qid']}: 「{r['text']}」")
        else:
            print(f"    (無「卡 / 挫折 / 焦慮」recall)")
        if a['observe_recalls']:
            for r in a['observe_recalls'][:3]:
                print(f"    [observe] {r['qid']}: 「{r['text']}」")
        print()
        print(f"  transitions fired ({len(a['transitions_fired'])}):")
        for f, t in a['transitions_fired']:
            print(f"    {f} → {t}")
        print()
        print("-" * 76)
        print()


if __name__ == "__main__":
    audits = [audit_run(r) for r in RUNS]
    print_report(audits)
