import { useEffect, useRef } from "react";

interface Props {
  onKeystroke: (ch: string, ts: number) => void;
  disabled?: boolean;
}

const PROMPT_LINES = {
  question: "對遠端工作者而言,最重要的環境訊號是什麼?",
  phase1: "Phase I(發散):列舉環境訊號,不設下限",
  phase2: "Phase II(聚斂):挑 3 項並用文字說明選擇理由",
};

export function TaskEditor({ onKeystroke, disabled }: Props) {
  const textareaRef = useRef<HTMLTextAreaElement>(null);

  useEffect(() => {
    if (!disabled) {
      textareaRef.current?.focus();
    }
  }, [disabled]);

  const handleKeyPress = (e: React.KeyboardEvent<HTMLTextAreaElement>) => {
    // Use char from key event (most reliable for IME)
    if (e.key && e.key.length === 1) {
      onKeystroke(e.key, Date.now());
    } else if (e.key === "Enter") {
      onKeystroke("\n", Date.now());
    }
  };

  // For Chinese IME input, also capture composition end
  const handleCompositionEnd = (e: React.CompositionEvent<HTMLTextAreaElement>) => {
    const composed = e.data;
    const ts = Date.now();
    for (const ch of composed) {
      onKeystroke(ch, ts);
    }
  };

  return (
    <section className="task-editor">
      <div className="task-prompt">
        <div className="question">{PROMPT_LINES.question}</div>
        <div className="phase-instruction">
          {PROMPT_LINES.phase1}
          <br />
          {PROMPT_LINES.phase2}
        </div>
      </div>
      <div className="editor-frame">
        <textarea
          ref={textareaRef}
          className="editor-textarea"
          onKeyPress={handleKeyPress}
          onCompositionEnd={handleCompositionEnd}
          placeholder="開始思考並列出環境訊號……"
          disabled={disabled}
          autoFocus
          spellCheck={false}
        />
      </div>
    </section>
  );
}
