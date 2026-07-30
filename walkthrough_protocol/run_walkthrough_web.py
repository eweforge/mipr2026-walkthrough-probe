"""走查 web UI 啟動腳本(FastAPI + React frontend)。

用法:
  Production:  python run_walkthrough_web.py <run_id> <persona> <condition>
  Test mode:   python run_walkthrough_web.py <run_id> <persona> <condition> --test

Test mode 用 puzzle_vars_TEST.yaml(縮短所有 threshold,5 分鐘內可跑遍全部功能)。

啟動 server on http://localhost:8765 → 自動開瀏覽器
"""
import sys
import webbrowser
from pathlib import Path
import threading
import time

import uvicorn

from harness.web import server as srv


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    flags = [a for a in sys.argv[1:] if a.startswith("--")]

    if len(args) != 3:
        print("Usage:")
        print("  Production:  python run_walkthrough_web.py <run_id> <persona> <condition>")
        print("  Test mode:   python run_walkthrough_web.py <run_id> <persona> <condition> --test")
        print("Example: python run_walkthrough_web.py run_P01_baseline_2026-05-21 P01 baseline")
        sys.exit(1)

    run_id, persona, condition = args[0], args[1], args[2]
    assert persona in ("P01", "P02"), f"persona must be P01 or P02, got {persona}"
    assert condition in ("baseline", "intervention"), f"condition invalid: {condition}"

    test_mode = "--test" in flags
    puzzle_vars_file = "puzzle_vars_TEST.yaml" if test_mode else "puzzle_vars_default.yaml"

    base = Path(__file__).parent
    srv.config.run_id = run_id
    srv.config.persona = persona
    srv.config.condition = condition
    srv.config.run_dir = base / "runs" / run_id
    srv.config.config_dir = base / "harness" / "config"
    srv.config.frontend_dist = base / "frontend" / "dist"
    srv.config.puzzle_vars_file = puzzle_vars_file
    srv.config.test_mode = test_mode
    srv.config.run_dir.mkdir(parents=True, exist_ok=True)
    srv.mount_static()

    # Auto-open browser after 1s
    def open_browser():
        time.sleep(1.2)
        webbrowser.open("http://localhost:8765")

    threading.Thread(target=open_browser, daemon=True).start()

    mode_banner = "⚠️  TEST MODE — 縮短 threshold,5 min 內跑遍全部" if test_mode else "PRODUCTION"
    print(f"\n  走查 web UI 啟動中... http://localhost:8765")
    print(f"  Run: {run_id}  ·  Persona: {persona}  ·  Condition: {condition}")
    print(f"  Mode: {mode_banner}")
    print(f"  Config: {puzzle_vars_file}")
    if not test_mode:
        print(f"\n  ▶ 走查 + 訪談結束後,記得跑:")
        print(f"      bash walkthrough_protocol/backup_run.sh {run_id}")
        print(f"    (把 runs/{run_id}/ commit + push 到 GitHub)\n")
    else:
        print()

    uvicorn.run(srv.app, host="127.0.0.1", port=8765, log_level="warning")


if __name__ == "__main__":
    main()
