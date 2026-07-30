import { useEffect, useRef, useState } from "react";
import { motion } from "framer-motion";
import { WalkthroughSocket } from "../lib/websocket";
import type { InterviewQuestion } from "../lib/types";

interface QAEntry {
  qid: string;
  question: string;
  action: string;
  answer?: string;
}

export function InterviewView() {
  const [history, setHistory] = useState<QAEntry[]>([]);
  const [currentQ, setCurrentQ] = useState<InterviewQuestion | null>(null);
  const [answer, setAnswer] = useState("");
  const [done, setDone] = useState(false);
  const [pending, setPending] = useState(false);
  const wsRef = useRef<WalkthroughSocket | null>(null);
  const bottomRef = useRef<HTMLDivElement | null>(null);

  useEffect(() => {
    const ws = new WalkthroughSocket("/ws/interview");
    wsRef.current = ws;

    ws.onMessage((msg: any) => {
      if (msg.type === "question") {
        setPending(false);
        if (msg.action === "結束") {
          setDone(true);
        } else {
          setCurrentQ({
            action: msg.action,
            question_id: msg.question_id,
            text: msg.text,
          });
        }
      } else if (msg.type === "interview_done") {
        setDone(true);
      }
    });

    ws.connect();
    return () => ws.close();
  }, []);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [history, currentQ]);

  const submitAnswer = () => {
    if (!currentQ || !answer.trim() || !wsRef.current) return;
    setHistory((h) => [
      ...h,
      {
        qid: currentQ.question_id ?? "?",
        question: currentQ.text ?? "",
        action: currentQ.action,
        answer: answer.trim(),
      },
    ]);
    wsRef.current.send({ type: "answer", text: answer.trim() });
    setAnswer("");
    setCurrentQ(null);
    setPending(true);
  };

  return (
    <motion.section
      className="interview"
      initial={{ opacity: 0, y: 12 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.4, ease: "easeOut" }}
    >
      <div className="interview-header">
        <div className="label">post-task interview</div>
        <h2>Reflection</h2>
      </div>

      <div className="qa-history">
        {history.map((item, idx) => (
          <motion.div
            key={idx}
            className="qa-item"
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            transition={{ duration: 0.3 }}
          >
            <div className="q-label">
              {item.action} · {item.qid}
            </div>
            <div className="q-text">{item.question}</div>
            <div className="a-text">{item.answer}</div>
          </motion.div>
        ))}

        {currentQ && (
          <motion.div
            className="qa-item"
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            transition={{ duration: 0.3 }}
          >
            <div className="q-label">
              {currentQ.action} · {currentQ.question_id ?? "?"}
            </div>
            <div className="q-text">{currentQ.text}</div>
          </motion.div>
        )}

        {pending && (
          <div style={{ fontFamily: "var(--font-mono)", fontSize: 11, color: "var(--ink-meta)", letterSpacing: "0.12em", textTransform: "uppercase" }}>
            ◆ awaiting llm decision...
          </div>
        )}

        <div ref={bottomRef} />
      </div>

      {done ? (
        <div className="interview-done">
          <div className="label">interview complete</div>
          <h2>Thank you.</h2>
        </div>
      ) : (
        <div className="answer-input-wrap">
          <textarea
            className="answer-input"
            value={answer}
            onChange={(e) => setAnswer(e.target.value)}
            placeholder="用具體動作描述回答(動詞 + timestamp / keystroke 序列)……"
            disabled={pending || !currentQ}
            onKeyDown={(e) => {
              if (e.key === "Enter" && (e.metaKey || e.ctrlKey)) {
                submitAnswer();
              }
            }}
          />
          <button
            type="button"
            className="answer-submit"
            onClick={submitAnswer}
            disabled={pending || !answer.trim() || !currentQ}
          >
            送出 · ⌘↵
          </button>
        </div>
      )}
    </motion.section>
  );
}
