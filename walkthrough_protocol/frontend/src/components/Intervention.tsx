import { AnimatePresence, motion } from "framer-motion";
import { useEffect, useState } from "react";
import type { InterventionPayload } from "../lib/types";

interface Props {
  intervention: InterventionPayload | null;
  onResponse: (interventionId: string, response: "accept" | "ignore" | "modify") => void;
  onDismiss: () => void;
}

export function Intervention({ intervention, onResponse, onDismiss }: Props) {
  const [responded, setResponded] = useState(false);

  // Reset responded flag when a new intervention arrives
  useEffect(() => {
    setResponded(false);
  }, [intervention?.intervention_id]);

  // Auto-dismiss after 120 seconds(超過 timeout 視為 ignore 由 backend 處理)
  useEffect(() => {
    if (!intervention) return;
    const timer = setTimeout(onDismiss, 120_000);
    return () => clearTimeout(timer);
  }, [intervention, onDismiss]);

  const handleClick = (response: "accept" | "ignore" | "modify") => {
    if (!intervention || responded) return;
    setResponded(true);
    onResponse(intervention.intervention_id, response);
    setTimeout(onDismiss, 400); // give user moment to see selection
  };

  return (
    <AnimatePresence>
      {intervention && (
        <motion.aside
          className="intervention-strip"
          initial={{ y: -64, opacity: 0 }}
          animate={{ y: 0, opacity: 1 }}
          exit={{ y: -32, opacity: 0 }}
          transition={{ type: "spring", stiffness: 240, damping: 28 }}
          key={intervention.intervention_id}
        >
          <span className="marker">⏵</span>
          <span className="text">{intervention.text}</span>
          <div className="intervention-actions">
            <button
              type="button"
              className="int-btn accept"
              disabled={responded}
              onClick={() => handleClick("accept")}
              title="採用此提示,改變方向"
            >
              採用
            </button>
            <button
              type="button"
              className="int-btn modify"
              disabled={responded}
              onClick={() => handleClick("modify")}
              title="部分採用 / 微調"
            >
              修改
            </button>
            <button
              type="button"
              className="int-btn ignore"
              disabled={responded}
              onClick={() => handleClick("ignore")}
              title="忽略,維持原方向"
            >
              忽略
            </button>
          </div>
        </motion.aside>
      )}
    </AnimatePresence>
  );
}
