"""走查 run 啟動腳本。

用法:python run_walkthrough.py <run_id> <persona> <condition>
範例:python run_walkthrough.py run_P01_baseline_2026-05-21 P01 baseline
"""
import sys
from pathlib import Path
from harness.main import WalkthroughRun


def main():
    if len(sys.argv) != 4:
        print("Usage: python run_walkthrough.py <run_id> <persona> <condition>")
        print("Example: python run_walkthrough.py run_P01_baseline_2026-05-21 P01 baseline")
        sys.exit(1)

    run_id, persona, condition = sys.argv[1], sys.argv[2], sys.argv[3]
    assert persona in ("P01", "P02"), f"persona must be P01 or P02, got {persona}"
    assert condition in ("baseline", "intervention"), f"condition invalid: {condition}"

    base = Path(__file__).parent
    run_dir = base / "runs" / run_id
    config_dir = base / "harness" / "config"

    run = WalkthroughRun(
        run_id=run_id,
        persona=persona,
        condition=condition,
        run_dir=run_dir,
        config_dir=config_dir,
    )
    run.run()


if __name__ == "__main__":
    main()
