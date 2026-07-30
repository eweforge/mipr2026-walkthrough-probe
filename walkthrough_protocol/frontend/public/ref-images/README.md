# Reference Images (Walkthrough Stimulus Material)

[繁體中文](README.zh-TW.md)

Six photographs of remote-work settings, shown in the walkthrough's reference panel.
They form part of the task scenario described in §III of the paper. An operator opening
one of these images is the trigger source for E005 (active observation), recorded as a
`reference_open` event in `runs/*/walkthrough_log.jsonl`.

## Scenes

The set spans different spatial configurations, lighting conditions, and levels of
ergonomic provision:

| File | Scene |
|---|---|
| `wfh-1.png` | Personal desk beside a window with natural light |
| `wfh-2.png` | Shared living room / open-plan work area |
| `wfh-3.png` | Smaller, more enclosed study |
| `wfh-4.png` | Multi-monitor ergonomic workstation |
| `wfh-5.png` | Workspace with plants and personal objects |
| `wfh-6.png` | Shared desk / dining-table setup |

Aspect ratio is roughly 10:7; exact dimensions need not match, as the CSS uses `cover`.
If a file is absent the UI falls back to a dashed "image not provided" placeholder
rather than a 404.

## Sources and licensing

The images were selected on 2026-05-19.

| File | Photographer | Platform | License |
|---|---|---|---|
| `wfh-1.png` | Taryn Elliott | Pexels | Pexels License |
| `wfh-2.png` | (not recorded) | Pexels | Pexels License |
| `wfh-3.png` | Igor Omilaev | Unsplash | Unsplash License |
| `wfh-4.png` | (not recorded) | Pexels | Pexels License |
| `wfh-5.png` | (not recorded) | Pexels | Pexels License |
| `wfh-6.png` | (not recorded) | Pexels | Pexels License |

**Licensing.** Both the Pexels License and the Unsplash License permit free download,
use, modification, and redistribution, including for commercial purposes, and neither
requires attribution. Redistributing these images as part of this package is therefore
consistent with their original terms.

**Completeness of the record.** Individual photographer names for `wfh-2`, `wfh-4`,
`wfh-5`, and `wfh-6` were not recorded per file at selection time; only the platform
and license were. Neither license requires attribution, so this does not affect the
legality of redistribution — but the attribution record is incomplete, and is stated
here as such rather than presented as a full provenance list.
