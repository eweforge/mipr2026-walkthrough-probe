"""RQ2 三標準自動驗證 script(V2-4c)。

Standard A: LCS 100% 文件化處置
Standard B: FSM 14 canonical 轉移 per-persona 全覆蓋
Standard C: 7 觀測欄位 per-persona 全非空

輸入:walkthrough_protocol/runs/ 下所有 run 資料夾
輸出:walkthrough_protocol/runs/rq2_verification_aggregate.md

────────────────────────────────────────────────────────────────────────────
量測範圍(重要 — 與論文 Fig 2 的數字不同,兩者並不矛盾)

本腳本只計算 **FSM strict 自動觸發** 的轉移覆蓋,即 walkthrough_log.jsonl 中
實際寫入的 fsm_transition 事件。論文 Fig 2 / §IV-A 引用的
「12/14 documented、2/14 未觀察」則是
    strict 6/14  +  researcher-annotated 6/14
的 cell-level 逐條判讀,annotated 部分依據 log 行為 signature × 訪談 cognitive
recall 的三角驗證,證據在 runs/p0{1,2}_review/,逐條對照表在
runs/_pdf_source.md §7.3-§8.2。本腳本無法(也不試圖)自動判定 annotated 覆蓋。

因此 Standard B 顯示 FAIL 是預期結果,代表「strict 未達全覆蓋」,
而非論文數字有誤。
────────────────────────────────────────────────────────────────────────────
"""
import json
from pathlib import Path
from collections import defaultdict

# 14 條 canonical transitions,編號與 runs/_pdf_source.md §7.2 及 paper Fig 2 一致
CANONICAL_TRANSITIONS = [
    ("BASELINE", "STRESS_HESITATION"),            # 1
    ("STRESS_HESITATION", "BASELINE"),            # 2
    ("STRESS_HESITATION", "STRESS_FAILURE"),      # 3
    ("BASELINE", "STRESS_FAILURE"),               # 4
    ("STRESS_FAILURE", "BASELINE"),               # 5
    ("STRESS_FAILURE", "STRESS_FRUSTRATION"),     # 6
    ("STRESS_FRUSTRATION", "STRESS_REJECTION"),   # 7
    ("STRESS_FRUSTRATION", "AMUSEMENT_SUCCESS"),  # 8   E007c
    ("STRESS_REJECTION", "BASELINE"),             # 9   E007a
    ("STRESS_REJECTION", "STRESS_FAILURE"),       # 10  E007b
    ("BASELINE", "ACTIVE_OBSERVATION"),           # 11
    ("ACTIVE_OBSERVATION", "BASELINE"),           # 12
    ("BASELINE", "AMUSEMENT_SUCCESS"),            # 13
    ("AMUSEMENT_SUCCESS", "BASELINE"),            # 14
]
EXPECTED_TRANSITIONS = set(CANONICAL_TRANSITIONS)
TRANSITION_NO = {t: i + 1 for i, t in enumerate(CANONICAL_TRANSITIONS)}

EXPECTED_OBS_COLS = {
    "subtle_indicator_visible_ms",
    "intervention_hint_shown_at_ms",
    "user_response_to_hint",
    "reference_browse_count",
    "reference_browse_diversity",
    "subsequent_task_outcome",
    "time_to_recovery_ms",
}

PERSONAS = ("P01", "P02")


def fmt_transitions(transitions):
    """把轉移集合排成 `#N FROM→TO` 的固定順序清單。"""
    if not transitions:
        return "(無)"
    ordered = sorted(transitions, key=lambda t: TRANSITION_NO.get(t, 99))
    return ", ".join(f"#{TRANSITION_NO[t]} {t[0]}→{t[1]}" for t in ordered)


def collect(runs_dir):
    per_persona_transitions = defaultdict(set)   # 只收 canonical
    per_persona_noncanonical = defaultdict(set)  # 終結轉移等,單獨列出不併入分子
    per_persona_obs_cols = defaultdict(set)
    lcs_total = 0
    lcs_documented = 0

    for run_dir in sorted(runs_dir.iterdir()):
        if not run_dir.is_dir() or not run_dir.name.startswith("run_"):
            continue

        persona = next((p for p in PERSONAS if p in run_dir.name), None)
        if persona is None:
            continue

        log_path = run_dir / "walkthrough_log.jsonl"
        if log_path.exists():
            with open(log_path, "r", encoding="utf-8") as f:
                for line in f:
                    event = json.loads(line)
                    if event.get("event_type") == "fsm_transition":
                        pair = (event["state_from"], event["state_to"])
                        if pair in EXPECTED_TRANSITIONS:
                            per_persona_transitions[persona].add(pair)
                        else:
                            per_persona_noncanonical[persona].add(pair)
                    for col in EXPECTED_OBS_COLS:
                        if event.get(col) is not None:
                            per_persona_obs_cols[persona].add(col)

        lcs_path = run_dir / "lcs.jsonl"
        if lcs_path.exists():
            with open(lcs_path, "r", encoding="utf-8") as f:
                for line in f:
                    entry = json.loads(line)
                    lcs_total += 1
                    if entry.get("resolution_method"):
                        lcs_documented += 1

    return (per_persona_transitions, per_persona_noncanonical,
            per_persona_obs_cols, lcs_total, lcs_documented)


def main():
    runs_dir = Path(__file__).parent / "runs"
    if not runs_dir.exists():
        print(f"No runs directory at {runs_dir}")
        return

    (transitions, noncanonical, obs_cols,
     lcs_total, lcs_documented) = collect(runs_dir)

    standard_a = (lcs_total == 0) or (lcs_documented == lcs_total)

    missing = {p: EXPECTED_TRANSITIONS - transitions[p] for p in PERSONAS}
    standard_b = all(not missing[p] for p in PERSONAS)

    combined = transitions["P01"] | transitions["P02"]
    combined_missing = EXPECTED_TRANSITIONS - combined

    missing_cols = {p: EXPECTED_OBS_COLS - obs_cols[p] for p in PERSONAS}
    standard_c = all(not missing_cols[p] for p in PERSONAS)

    n = len(EXPECTED_TRANSITIONS)
    lines = [
        "# RQ2 三標準 Verification Report",
        "",
        "Generated: auto by `verify_rq2.py`",
        "",
        "> **量測範圍**:本報告只計算 **FSM strict 自動觸發** 的轉移覆蓋"
        "(walkthrough_log.jsonl 中實際寫入的 fsm_transition 事件)。",
        "> 論文 Fig 2 / §IV-A 的「12/14 documented、2/14 未觀察」為 "
        "**strict + researcher-annotated** 的 cell-level 判讀,",
        "> annotated 部分依 log 行為 signature × 訪談 cognitive recall 三角驗證,"
        "證據見 `runs/p01_review/`、`runs/p02_review/`,",
        "> 逐條對照見 `runs/_pdf_source.md` §7.3-§8.2。"
        "**Standard B 的 FAIL 代表 strict 未達全覆蓋,不代表論文數字有誤。**",
        "",
        "## Standard A: LCS 100% 文件化處置",
        "",
        f"- 總 LCS entries: {lcs_total}",
        f"- 已文件化處置: {lcs_documented}",
        f"- **Pass: {standard_a}**",
        "",
        f"## Standard B: FSM {n} canonical 轉移 per-persona 全覆蓋(strict only)",
        "",
    ]

    for p in PERSONAS:
        covered = transitions[p]
        lines += [
            f"- **{p} strict 覆蓋: {len(covered)} / {n}**",
            f"  - 已觸發: {fmt_transitions(covered)}",
            f"  - 未觸發: {fmt_transitions(missing[p])}",
        ]
        if noncanonical[p]:
            extra = ", ".join(f"{a}→{b}" for a, b in sorted(noncanonical[p]))
            lines.append(
                f"  - (另觀察到 {len(noncanonical[p])} 種非 canonical 轉移,"
                f"不計入分子:{extra})"
            )
    lines += [
        f"- **P01 ∪ P02 合併 strict 覆蓋: {len(combined)} / {n}**",
        f"  - 合併後仍未觸發: {fmt_transitions(combined_missing)}",
        f"- **Pass: {standard_b}**（判定條件:每個 persona 各自 {n}/{n}）",
        "",
        "## Standard C: 7 觀測欄位 per-persona 全非空",
        "",
    ]

    for p in PERSONAS:
        cols = obs_cols[p]
        lines += [
            f"- **{p} 覆蓋: {len(cols)} / {len(EXPECTED_OBS_COLS)}**",
            f"  - 已填: {', '.join(sorted(cols)) if cols else '(無)'}",
            f"  - 缺少: {', '.join(sorted(missing_cols[p])) if missing_cols[p] else '(無)'}",
        ]
    lines += [
        f"- **Pass: {standard_c}**",
        "",
        "## 結論",
        "",
        f"- A (LCS 文件化): {'PASS' if standard_a else 'FAIL'}",
        f"- B (strict 轉移覆蓋): {'PASS' if standard_b else 'FAIL'}",
        f"- C (觀測欄位): {'PASS' if standard_c else 'FAIL'}",
        "",
        "任何 fail 的標準寫進 §3.6 LCS emergent 或 §5.5 limitations。",
        "",
    ]

    report = "\n".join(lines)
    report_path = runs_dir / "rq2_verification_aggregate.md"
    report_path.write_text(report, encoding="utf-8")

    print(f"A (LCS 文件化)      : {'PASS' if standard_a else 'FAIL'}")
    for p in PERSONAS:
        print(f"B ({p} strict 覆蓋) : {len(transitions[p])}/{n}")
    print(f"B (合併 strict 覆蓋) : {len(combined)}/{n}  "
          f"→ {'PASS' if standard_b else 'FAIL'} (需每 persona 各自全覆蓋)")
    for p in PERSONAS:
        print(f"C ({p} 觀測欄位)    : {len(obs_cols[p])}/{len(EXPECTED_OBS_COLS)}")
    print(f"C                   : {'PASS' if standard_c else 'FAIL'}")
    print(f"\nReport written to {report_path}")


if __name__ == "__main__":
    main()
