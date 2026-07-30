/**
 * Task prompts:test mode 使用簡單通用題目,避免 user 在 test 時就把
 * production 真題的 cognitive work 先做掉,污染正式走查的 freshness。
 *
 * Test 題目刻意選跟 SC02-EC「環境訊號」無關的日常 divergent+convergent 範例,
 * 確保不會 bleed 到正式 P01/P02 走查。
 */

export interface TaskPrompt {
  scenarioCode: string;
  question: string;
  phase1Instruction: string;
  phase2Instruction: string;
}

export const PRODUCTION_PROMPT: TaskPrompt = {
  scenarioCode: "SC02-EC",
  question: "對遠端工作者而言,最重要的環境訊號是什麼?",
  phase1Instruction: "Phase I(發散):列舉環境訊號,不設下限",
  phase2Instruction: "Phase II(聚斂):從 Phase I 列出的訊號中,挑 3 項並用文字說明選擇理由",
};

export const TEST_PROMPT: TaskPrompt = {
  scenarioCode: "TEST-LUNCH",
  question: "想想你今天可能會買的午餐有哪些選擇?",
  phase1Instruction: "Phase I(發散):列舉午餐選項,不設下限",
  phase2Instruction: "Phase II(聚斂):從 Phase I 列出的選項中,挑 3 個並用文字說明選擇理由",
};

export function getTaskPrompt(testMode: boolean | undefined): TaskPrompt {
  return testMode ? TEST_PROMPT : PRODUCTION_PROMPT;
}
