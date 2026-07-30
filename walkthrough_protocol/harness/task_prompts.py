"""Task prompts(backend 版,鏡像 frontend/src/lib/taskPrompts.ts)。

供 LLM Wizard 動態 inject 任務內容到 system prompt,使介入訊息貼合當前任務主題。
"""

PRODUCTION_PROMPT = {
    "scenario_code": "SC02-EC",
    "question": "對遠端工作者而言,最重要的環境訊號是什麼?",
    "phase1_instruction": "列舉環境訊號,不設下限",
    "phase2_instruction": "從 Phase I 列出的訊號中,挑 3 項並用文字說明選擇理由",
    "phase2_target_selections": 3,
    "domain": "遠端工作環境訊號",
    "example_good_reframe": "「環境訊號也許不是 visible 的,而是 ambient 的」(角度轉換)",
    "example_bad_info": "「環境訊號還包括聲音、氣味」(這只是告知資訊)",
}

TEST_PROMPT = {
    "scenario_code": "TEST-LUNCH",
    "question": "想想你今天可能會買的午餐有哪些選擇?",
    "phase1_instruction": "列舉午餐選項,不設下限",
    "phase2_instruction": "從 Phase I 列出的選項中,挑 3 個並用文字說明選擇理由",
    "phase2_target_selections": 3,
    "domain": "午餐選項",
    "example_good_reframe": "「也許午餐不只看口味,也看心情或方便程度」(角度轉換)",
    "example_bad_info": "「常見的午餐還有便當、麵食、簡餐」(這只是列舉選項)",
}


def get_task_prompt(test_mode: bool) -> dict:
    """根據 test_mode 回傳對應 task prompt dict。"""
    return TEST_PROMPT if test_mode else PRODUCTION_PROMPT
