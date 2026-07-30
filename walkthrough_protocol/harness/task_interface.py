"""任務介面:tkinter UI 顯示兩階段認知任務 + 側邊面板宣告。

設計原則:
- Phase 1 / Phase 2 切換 = 開新 section #(user 按按鈕 declare)
- Persona banner = 系統狀態(顯示 active persona,不是 user ritual)
- 側邊面板按鈕:declare 模態切換、開啟 reference、結束 run
"""
import tkinter as tk
from tkinter import ttk
from typing import Callable
import time


# 配色(明確指定,避免被 macOS dark mode 影響)
COLOR_BANNER_BG = "#2c3e50"      # 深藍灰
COLOR_BANNER_FG = "#ffffff"      # 白
COLOR_MAIN_BG = "#ffffff"        # 主區白
COLOR_TEXT_FG = "#2c3e50"        # 主文字深藍灰
COLOR_SIDE_BG = "#ecf0f1"        # 側邊淺灰
COLOR_SIDE_FG = "#2c3e50"        # 側邊文字深藍灰
COLOR_SIDE_HEADING = "#34495e"   # 側邊區段標題
COLOR_INTERVENTION_BG = "#f39c12"  # 介入提示橙
COLOR_INTERVENTION_FG = "#1a1a1a"  # 介入提示文字
COLOR_ACCENT = "#3498db"         # 按鈕高亮


class TaskInterface:
    """tkinter UI for SC02-EC two-phase cognitive task."""

    def __init__(self,
                 active_persona: str,  # "P01" or "P02"
                 condition: str,        # "baseline" or "intervention"
                 on_keystroke: Callable[[str, int], None],
                 on_modality_switch: Callable[[str, str, int], None],
                 on_reference_open: Callable[[str, int], None],
                 on_phase_transition: Callable[[int, int], None],
                 on_run_end: Callable[[], None]):
        self.root = tk.Tk()
        self.root.title(f"走查 - {active_persona} {condition}")
        self.root.geometry("1100x720")
        self.root.configure(bg=COLOR_MAIN_BG)

        # Callbacks
        self.on_keystroke = on_keystroke
        self.on_modality_switch = on_modality_switch
        self.on_reference_open = on_reference_open
        self.on_phase_transition = on_phase_transition
        self.on_run_end = on_run_end

        # 狀態
        self.current_phase = 1
        self.current_modality = "text"

        # ttk style 統一按鈕外觀
        style = ttk.Style()
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure("Action.TButton",
                        font=("Arial", 11),
                        padding=(8, 6),
                        background="#ffffff",
                        foreground=COLOR_TEXT_FG)
        style.map("Action.TButton",
                  background=[("active", COLOR_ACCENT)],
                  foreground=[("active", "#ffffff")])
        style.configure("End.TButton",
                        font=("Arial", 11, "bold"),
                        padding=(8, 6),
                        background="#e74c3c",
                        foreground="#ffffff")
        style.map("End.TButton",
                  background=[("active", "#c0392b")])

        # Banner(persona + condition)
        banner = tk.Frame(self.root, bg=COLOR_BANNER_BG, height=48)
        banner.pack(fill=tk.X)
        banner.pack_propagate(False)
        banner_text = f"ACTIVE PERSONA: {active_persona}   |   CONDITION: {condition}   |   PHASE: 1 (發散)"
        self.banner_label = tk.Label(banner, text=banner_text,
                                     bg=COLOR_BANNER_BG, fg=COLOR_BANNER_FG,
                                     font=("Helvetica", 14, "bold"))
        self.banner_label.pack(pady=12)

        # 主區
        main_frame = tk.Frame(self.root, bg=COLOR_MAIN_BG)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=14, pady=14)

        # 任務題目
        task_label = tk.Label(
            main_frame,
            text=("任務:對遠端工作者而言,最重要的環境訊號是什麼?\n"
                  "Phase 1(發散):列舉環境訊號,不設下限\n"
                  "Phase 2(聚斂):挑 3 項並用文字說明選擇理由"),
            font=("Helvetica", 12),
            justify=tk.LEFT,
            bg=COLOR_MAIN_BG,
            fg=COLOR_TEXT_FG,
        )
        task_label.pack(anchor=tk.W, pady=(0, 12))

        # 內容區(text area + side panel)
        content_frame = tk.Frame(main_frame, bg=COLOR_MAIN_BG)
        content_frame.pack(fill=tk.BOTH, expand=True)

        # 文字編輯區
        self.text_area = tk.Text(
            content_frame,
            font=("Menlo", 14),
            wrap=tk.WORD,
            bg=COLOR_MAIN_BG,
            fg=COLOR_TEXT_FG,
            insertbackground=COLOR_TEXT_FG,
            relief=tk.SOLID,
            borderwidth=1,
            highlightthickness=0,
            padx=10,
            pady=10,
        )
        self.text_area.pack(fill=tk.BOTH, expand=True, side=tk.LEFT)
        self.text_area.bind("<KeyPress>", self._on_key_press)

        # 側邊面板
        side_panel = tk.Frame(content_frame, width=220, bg=COLOR_SIDE_BG)
        side_panel.pack(side=tk.RIGHT, fill=tk.Y, padx=(14, 0))
        side_panel.pack_propagate(False)

        # 側邊面板標題
        tk.Label(side_panel, text="側邊面板",
                 bg=COLOR_SIDE_BG, fg=COLOR_SIDE_HEADING,
                 font=("Helvetica", 13, "bold")).pack(pady=(14, 12))

        # 模態切換
        tk.Label(side_panel, text="切換到模態",
                 bg=COLOR_SIDE_BG, fg=COLOR_SIDE_HEADING,
                 font=("Helvetica", 11, "bold")).pack(pady=(8, 4))
        for modality in ["text", "sketch", "diagram"]:
            ttk.Button(side_panel, text=modality, style="Action.TButton",
                       command=lambda m=modality: self._switch_modality(m)
                       ).pack(pady=2, padx=14, fill=tk.X)

        # 開啟 reference
        tk.Label(side_panel, text="開啟 reference",
                 bg=COLOR_SIDE_BG, fg=COLOR_SIDE_HEADING,
                 font=("Helvetica", 11, "bold")).pack(pady=(20, 4))
        for ref_type in ["text_doc", "image", "video"]:
            ttk.Button(side_panel, text=ref_type, style="Action.TButton",
                       command=lambda r=ref_type: self._open_reference(r)
                       ).pack(pady=2, padx=14, fill=tk.X)

        # Phase 切換
        tk.Label(side_panel, text="任務階段",
                 bg=COLOR_SIDE_BG, fg=COLOR_SIDE_HEADING,
                 font=("Helvetica", 11, "bold")).pack(pady=(20, 4))
        self.phase_btn = ttk.Button(side_panel, text="進入 Phase 2",
                                    style="Action.TButton",
                                    command=self._transition_phase)
        self.phase_btn.pack(pady=2, padx=14, fill=tk.X)

        # 結束 run(底部)
        tk.Frame(side_panel, bg=COLOR_SIDE_BG, height=1).pack(expand=True)
        ttk.Button(side_panel, text="結束 run",
                   style="End.TButton",
                   command=self._end_run
                   ).pack(pady=(8, 14), padx=14, fill=tk.X)

        # 介入顯示區(初始隱藏)
        self.intervention_label = tk.Label(
            self.root, text="",
            bg=COLOR_INTERVENTION_BG, fg=COLOR_INTERVENTION_FG,
            font=("Helvetica", 13, "bold"),
            wraplength=1000,
            padx=14, pady=10,
        )

    def _on_key_press(self, event) -> None:
        if event.char:
            ts = int(time.time() * 1000)
            self.on_keystroke(event.char, ts)

    def _switch_modality(self, new_modality: str) -> None:
        ts = int(time.time() * 1000)
        old = self.current_modality
        self.on_modality_switch(old, new_modality, ts)
        self.current_modality = new_modality

    def _open_reference(self, ref_type: str) -> None:
        ts = int(time.time() * 1000)
        self.on_reference_open(ref_type, ts)

    def _transition_phase(self) -> None:
        if self.current_phase == 1:
            self.current_phase = 2
            self.banner_label.config(
                text=self.banner_label.cget("text").replace(
                    "PHASE: 1 (發散)", "PHASE: 2 (聚斂)")
            )
            self.phase_btn.config(state=tk.DISABLED)
            ts = int(time.time() * 1000)
            self.on_phase_transition(1, ts)

    def _end_run(self) -> None:
        if getattr(self, "_ending", False):
            return
        self._ending = True
        self.on_run_end()
        self.root.destroy()

    def show_intervention(self, text: str) -> None:
        """顯示介入提示在頂部(120 秒後自動隱藏)。"""
        self.intervention_label.config(text=f"💡  {text}")
        self.intervention_label.pack(fill=tk.X, padx=14, pady=(0, 8))
        self.root.after(120000, lambda: self.intervention_label.pack_forget())

    def run(self) -> None:
        self.root.mainloop()
