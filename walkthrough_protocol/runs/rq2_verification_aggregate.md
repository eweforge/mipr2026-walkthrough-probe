# RQ2 三標準 Verification Report

Generated: auto by `verify_rq2.py`

> **量測範圍**:本報告只計算 **FSM strict 自動觸發** 的轉移覆蓋(walkthrough_log.jsonl 中實際寫入的 fsm_transition 事件)。
> 論文 Fig 2 / §IV-A 的「12/14 documented、2/14 未觀察」為 **strict + researcher-annotated** 的 cell-level 判讀,
> annotated 部分依 log 行為 signature × 訪談 cognitive recall 三角驗證,證據見 `runs/p01_review/`、`runs/p02_review/`,
> 逐條對照見 `runs/_pdf_source.md` §7.3-§8.2。**Standard B 的 FAIL 代表 strict 未達全覆蓋,不代表論文數字有誤。**

## Standard A: LCS 100% 文件化處置

- 總 LCS entries: 0
- 已文件化處置: 0
- **Pass: True**

## Standard B: FSM 14 canonical 轉移 per-persona 全覆蓋(strict only)

- **P01 strict 覆蓋: 6 / 14**
  - 已觸發: #1 BASELINE→STRESS_HESITATION, #2 STRESS_HESITATION→BASELINE, #4 BASELINE→STRESS_FAILURE, #5 STRESS_FAILURE→BASELINE, #13 BASELINE→AMUSEMENT_SUCCESS, #14 AMUSEMENT_SUCCESS→BASELINE
  - 未觸發: #3 STRESS_HESITATION→STRESS_FAILURE, #6 STRESS_FAILURE→STRESS_FRUSTRATION, #7 STRESS_FRUSTRATION→STRESS_REJECTION, #8 STRESS_FRUSTRATION→AMUSEMENT_SUCCESS, #9 STRESS_REJECTION→BASELINE, #10 STRESS_REJECTION→STRESS_FAILURE, #11 BASELINE→ACTIVE_OBSERVATION, #12 ACTIVE_OBSERVATION→BASELINE
  - (另觀察到 2 種非 canonical 轉移,不計入分子:BASELINE→TIMEOUT_OR_FAIL, STRESS_HESITATION→TIMEOUT_OR_FAIL)
- **P02 strict 覆蓋: 4 / 14**
  - 已觸發: #1 BASELINE→STRESS_HESITATION, #2 STRESS_HESITATION→BASELINE, #13 BASELINE→AMUSEMENT_SUCCESS, #14 AMUSEMENT_SUCCESS→BASELINE
  - 未觸發: #3 STRESS_HESITATION→STRESS_FAILURE, #4 BASELINE→STRESS_FAILURE, #5 STRESS_FAILURE→BASELINE, #6 STRESS_FAILURE→STRESS_FRUSTRATION, #7 STRESS_FRUSTRATION→STRESS_REJECTION, #8 STRESS_FRUSTRATION→AMUSEMENT_SUCCESS, #9 STRESS_REJECTION→BASELINE, #10 STRESS_REJECTION→STRESS_FAILURE, #11 BASELINE→ACTIVE_OBSERVATION, #12 ACTIVE_OBSERVATION→BASELINE
  - (另觀察到 1 種非 canonical 轉移,不計入分子:STRESS_HESITATION→TIMEOUT_OR_FAIL)
- **P01 ∪ P02 合併 strict 覆蓋: 6 / 14**
  - 合併後仍未觸發: #3 STRESS_HESITATION→STRESS_FAILURE, #6 STRESS_FAILURE→STRESS_FRUSTRATION, #7 STRESS_FRUSTRATION→STRESS_REJECTION, #8 STRESS_FRUSTRATION→AMUSEMENT_SUCCESS, #9 STRESS_REJECTION→BASELINE, #10 STRESS_REJECTION→STRESS_FAILURE, #11 BASELINE→ACTIVE_OBSERVATION, #12 ACTIVE_OBSERVATION→BASELINE
- **Pass: False**（判定條件:每個 persona 各自 14/14）

## Standard C: 7 觀測欄位 per-persona 全非空

- **P01 覆蓋: 4 / 7**
  - 已填: intervention_hint_shown_at_ms, reference_browse_count, reference_browse_diversity, user_response_to_hint
  - 缺少: subsequent_task_outcome, subtle_indicator_visible_ms, time_to_recovery_ms
- **P02 覆蓋: 4 / 7**
  - 已填: intervention_hint_shown_at_ms, reference_browse_count, reference_browse_diversity, user_response_to_hint
  - 缺少: subsequent_task_outcome, subtle_indicator_visible_ms, time_to_recovery_ms
- **Pass: False**

## 結論

- A (LCS 文件化): PASS
- B (strict 轉移覆蓋): FAIL
- C (觀測欄位): FAIL

任何 fail 的標準寫進 §3.6 LCS emergent 或 §5.5 limitations。
