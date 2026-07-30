import { AnimatePresence, motion } from "framer-motion";
import { useState } from "react";

interface Props {
  refType: "text_doc" | "image" | null;
  onClose: () => void;
}

const TITLES: Record<string, string> = {
  text_doc: "Reference · 文獻摘要",
  image: "Reference · 圖像參考",
};

export function ReferenceModal({ refType, onClose }: Props) {
  return (
    <AnimatePresence>
      {refType && (
        <motion.div
          className="modal-backdrop"
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          exit={{ opacity: 0 }}
          transition={{ duration: 0.2 }}
          onClick={onClose}
        >
          <motion.div
            className="modal-panel"
            initial={{ y: 20, opacity: 0 }}
            animate={{ y: 0, opacity: 1 }}
            exit={{ y: 10, opacity: 0 }}
            transition={{ type: "spring", stiffness: 260, damping: 28 }}
            onClick={(e) => e.stopPropagation()}
          >
            <header className="modal-header">
              <div>
                <div className="modal-eyebrow">reference material</div>
                <h2>{TITLES[refType] ?? refType}</h2>
              </div>
              <button type="button" className="modal-close" onClick={onClose}>
                ✕ close
              </button>
            </header>
            <div className="modal-body">
              {refType === "text_doc" && <TextDocContent />}
              {refType === "image" && <ImageGalleryContent />}
            </div>
            <footer className="modal-footer">
              <span className="modal-meta">
                本素材為走查情境之 stimulus reference;引用之文獻為實際發表之同儕審閱研究,
                整理範圍與選擇為設計者主觀策展,非系統性 literature review。
              </span>
            </footer>
          </motion.div>
        </motion.div>
      )}
    </AnimatePresence>
  );
}

function TextDocContent() {
  return (
    <article className="ref-article">
      <h3>遠端工作環境訊號 — 文獻摘要</h3>
      <p className="article-meta">
        跨領域文獻整理,涵蓋環境心理學 / 建築物理 / HCI / CSCW 四領域
      </p>
      <hr />

      <h4>1. 視覺訊號 — 自然光與窗景</h4>
      <p>
        Jamrozik 等人 (2019) 在一項 14 週的受控交叉設計實驗中發現,
        增加自然採光與窗景的辦公空間使受測者的工作記憶與抑制控制顯著提升,
        並降低眼疲勞主觀評分。家庭工作空間的環境照度常僅約 50–100 lux,
        遠低於傳統辦公室約 500 lux 的水準。
      </p>
      <p className="ref-cite">
        Jamrozik, A., Clements, N., Hasan, S. S., Zhao, J., Zhang, R., Campanella, C., …
        Bauer, B. (2019). Access to daylight and view in an office improves cognitive
        performance and satisfaction and reduces eyestrain: A controlled crossover study.
        <em>Building and Environment</em>, 165, 106379.
      </p>

      <h4>2. 聽覺訊號 — 環境噪音與白噪音</h4>
      <p>
        Mehta、Zhu 與 Cheema (2012) 跨五個實驗指出,中等噪音(約 70 dB)相較低噪音(50 dB)
        會提升創意任務表現,而高噪音(85 dB)反而抑制;機制是中等噪音提升處理難度,
        誘發更抽象的認知層級。Awada 等人 (2022) 進一步在白噪音情境下發現,
        45 dB 白噪音對持續性注意力與創意都優於 65 dB,意即「適度低背景」可能優於「主動掩蓋」。
      </p>
      <p className="ref-cite">
        Mehta, R., Zhu, R., &amp; Cheema, A. (2012). Is noise always bad? Exploring the
        effects of ambient noise on creative cognition. <em>Journal of Consumer Research</em>,
        39(4), 784–799.
      </p>
      <p className="ref-cite">
        Awada, M., Becerik-Gerber, B., Lucas, G., &amp; Roll, S. C. (2022). Cognitive
        performance, creativity and stress levels of neurotypical young adults under
        different white noise levels. <em>Scientific Reports</em>, 12, 14566.
      </p>

      <h4>3. 觸覺與本體感 — 座椅與肌骨負荷</h4>
      <p>
        Narainsamy 等人 (2025) 對 110 位學術人員疫情期間遠端工作的調查發現,
        54.5% 反映頸部疼痛、59.1% 反映背部疼痛,主因包括延長工時、缺乏中斷、
        以及非人因設計的家具替代品。座椅選擇對 ≥ 6 小時連續坐姿的長期肌骨負荷影響顯著。
      </p>
      <p className="ref-cite">
        Narainsamy, N., Akpa-Inyang, F. F., Onwubu, S. C., Govender, N., &amp;
        Pillay, J. D. (2025). Ergonomic challenges and musculoskeletal pain during remote
        working: A study of academic staff at a selected university in South Africa during
        the COVID-19 pandemic. <em>International Journal of Environmental Research and
        Public Health</em>, 22(1), 79.
      </p>

      <h4>4. 社交臨在 — Ambient awareness 在遠端</h4>
      <p>
        Margariti 等人 (2021) 探討遠端工作者在家環境中的體驗,指出與同事的「ambient awareness」
        (背景知覺)在 co-located 環境是被動取得,但在遠端必須主動透過刻意設計的訊號維持;
        過高的同步社交臨在(視訊背景人臉、頻繁通知)反而會壓制深度思考的孵化階段。
      </p>
      <p className="ref-cite">
        Margariti, V., Ali, A. K., Benthem de Grave, M., Verweij, D., Smeddinck, J., &amp;
        Kirk, D. (2021). Understanding the experiences of remote workers: Opportunities for
        ambient workspaces at home. <em>Frontiers in Computer Science</em>, 3, 673585.
      </p>

      <h4>5. 氛圍訊號 — 個人化與長期 well-being</h4>
      <p>
        Wells (2000) 對 20 家公司、338 位辦公室工作者的問卷與訪談發現,
        工作空間個人化(植物、藝術品、個人物件)與 employee well-being 有間接正向關聯,
        中介變項為物理環境滿意度與工作滿意度;公司允許個人化的政策亦與 organizational well-being 相關。
      </p>
      <p className="ref-cite">
        Wells, M. M. (2000). Office clutter or meaningful personal displays: The role of
        office personalization in employee and organizational well-being. <em>Journal of
        Environmental Psychology</em>, 20(3), 239–255.
      </p>
    </article>
  );
}

const REF_IMAGES = [
  { file: "wfh-1.png", caption: "場景 1 · 自然光窗景旁的個人工作桌" },
  { file: "wfh-2.png", caption: "場景 2 · 共用客廳 / 開放式工作區" },
  { file: "wfh-3.png", caption: "場景 3 · 較封閉的小型書房空間" },
  { file: "wfh-4.png", caption: "場景 4 · 多螢幕配置的人因設計工作站" },
  { file: "wfh-5.png", caption: "場景 5 · 加入植物 / 個人物件的工作空間" },
  { file: "wfh-6.png", caption: "場景 6 · 共用桌面 / 餐桌型工作場景" },
];

function ImageGalleryContent() {
  return (
    <div className="ref-gallery">
      <p className="article-meta">
        遠端工作環境影像範例(6 張,涵蓋不同空間配置 / 光照 / 私密度 / 人因等級)
      </p>
      <div className="gallery-grid">
        {REF_IMAGES.map((img, idx) => (
          <RefImage key={img.file} src={`/ref-images/${img.file}`} caption={img.caption} idx={idx} />
        ))}
      </div>
    </div>
  );
}

function RefImage({ src, caption, idx }: { src: string; caption: string; idx: number }) {
  const [errored, setErrored] = useState(false);
  return (
    <figure>
      {errored ? (
        <div className="ref-image-fallback">
          <span className="ref-image-fallback-num">{idx + 1}</span>
          <span className="ref-image-fallback-hint">圖像尚未提供</span>
        </div>
      ) : (
        <img
          src={src}
          alt={caption}
          loading="lazy"
          onError={() => setErrored(true)}
        />
      )}
      <figcaption>{caption}</figcaption>
    </figure>
  );
}
