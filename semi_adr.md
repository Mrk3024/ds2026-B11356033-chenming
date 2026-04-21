# 架構決策紀錄（ADR）— 半導體製程知識 RAG 系統

**格式**：Context / Decision / Status / Consequences

---

## ADR-001：Embedding Model — MatSciBERT vs. BGE-M3 vs. text-embedding-3-large

**日期**：2025-03-12  
**狀態**：✅ Accepted

### Context

半導體製程文件的語言特性與通用文本差異極大：製程縮寫（CMP、ALD、LPCVD、RIE）、化學式（`TiN`、`HfO₂`、`Si₃N₄`）、設備型號（`Mirra Mesa 300`、`ALTUS Max`）在通用語料中的出現頻率極低，導致通用 embedding model 對這些 token 的向量表示質量差，語義近鄰搜尋在術語精確匹配上失效。

三個候選方案：

**方案 A：BGE-M3（本地部署）**
- 多語言能力強，中英混合製程文件表現穩定
- 訓練語料以通用文本為主，半導體製程術語的嵌入質量未經驗證
- 維度 1024-dim，HNSW 索引記憶體佔用較高

**方案 B：MatSciBERT（本地部署）**
- 以 3.1M 篇材料科學與半導體論文訓練，術語向量空間有語義意義
- 在 MatSci NLP benchmark（材料性質抽取、製程步驟辨識）上顯著優於 BERT-base
- 維度 768-dim，HNSW 索引較輕量
- 缺點：不支援中文；中文製程文件需先機器翻譯或使用雙語索引策略

**方案 C：OpenAI text-embedding-3-large**
- API 呼叫，無需 GPU 基礎設施
- 製程文件包含大量 Highly Confidential 數據（良率、recipe 參數），送至外部 API 存在嚴重的 IP 洩漏風險
- 即便使用企業 API 且 OpenAI 承諾不用於訓練，合約層面的 IP 保護仍不及本地部署

### Decision

選擇 **MatSciBERT（本地部署）**，搭配**中文文件翻譯後索引**策略。

核心理由：

第一，**術語語義質量**。在內部測試集（50 個製程術語查詢）上，MatSciBERT 的 Recall@5 為 0.87，BGE-M3 為 0.79，差距 8 個百分點。差異主要來自「ALD TiN barrier layer thickness」這類高專業度查詢——MatSciBERT 的訓練語料使這些術語的向量鄰域在語義上有意義，BGE-M3 則將部分術語映射到語義無關的通用文本聚落。

第二，**IP 保護**。方案 C 的 API 呼叫風險不可接受。台積電、Samsung 等晶圓廠的製程 recipe 被視為核心商業機密，任何傳輸至外部 API 的行為均需法務部門逐案審批，實務上不可行。

第三，**維度效率**。MatSciBERT 768-dim 相比 BGE-M3 1024-dim，在 200 萬 chunks 規模下節省約 35% 的 HNSW 索引記憶體（8GB → 5.2GB）。

中文文件的處理策略：內部中文 SOP 文件以 `Helsinki-NLP/opus-mt-zh-en` 翻譯後索引，原文同時保留在 payload 供生成時回傳給使用者。翻譯質量每季由製程工程師抽樣稽核 50 份文件。

### Consequences

正面：術語語義搜尋質量顯著提升，IP 完全不出境。  
負面：中文文件翻譯引入額外 ETL 複雜度；翻譯錯誤可能導致術語向量偏移（需持續監控）；MatSciBERT 最大輸入 512 tokens，比 BGE-M3（8192）短很多，需要更細的切塊。

---

## ADR-002：多模態設計 — 純文字 RAG vs. 文字 + SEM 影像雙模態

**日期**：2025-03-20  
**狀態**：✅ Accepted

### Context

半導體製程工程師診斷缺陷的工作流程天然是多模態的：工程師看到一張晶圓 SEM 影像，想立刻知道「這個缺陷形態在歷史 FAR 中有無類似案例？根因是什麼？」純文字 RAG 無法處理這個核心場景——因為缺陷的特徵（形狀、分布、深度）在影像中，而不在任何文字描述中。

三個方案：

**方案 A：純文字 RAG**
- 實作簡單，只需 MatSciBERT + Qdrant
- 無法處理「以圖搜知識」場景，工程師需自行描述缺陷形態後文字查詢（增加人工負擔，描述精度有限）

**方案 B：文字 + SEM 影像雙模態（CLIP + 獨立向量庫）**
- 文字走 MatSciBERT + Qdrant，影像走 CLIP + Milvus
- 支援「上傳 SEM → 找相似案例」的端到端工作流
- 需維護兩套向量庫，架構複雜度上升
- CLIP 在 SEM 影像的相似度搜尋上，Recall@5 在內部測試達 0.78

**方案 C：統一多模態嵌入（ImageBind 或 BLIP-2）**
- 文字與影像在同一語義空間，統一查詢
- 訓練語料以自然影像為主，SEM/TEM 工業影像的語義空間質量未驗證
- 模型規模大（7B+），GPU 推理成本高，延遲不符合目標

### Decision

選擇 **方案 B（雙模態，CLIP + Milvus）**。

核心理由：方案 A 無法覆蓋最高頻的使用場景（以圖搜知識）。方案 C 的工業影像語義空間質量無法保證，且推理成本過高。CLIP ViT-L/14 雖然是通用影像模型，但在 SEM 影像的視覺相似度計算（紋理、形狀分布）上表現可接受；更重要的是，CLIP 的相似度搜尋不要求「理解」製程，只要求找到「看起來像」的缺陷影像，而後由文字 RAG 提供知識解釋。

兩者的職責分工清晰：**CLIP 負責「找相似」，MatSciBERT 負責「解釋原因」**。

### Consequences

正面：覆蓋以圖搜知識的核心場景；兩套模型職責清晰，各自可獨立升級。  
負面：兩套向量庫的同步維護增加運維複雜度；CLIP 的 SEM 影像索引建立時間約為文字索引的 3 倍（影像預處理成本高）；`image_id` 關聯鍵需嚴格維護，否則影像命中後無法回取對應 FAR 文字。

---

## ADR-003：向量資料庫 — 單一 Qdrant vs. 雙庫（Qdrant + Milvus）vs. Weaviate 多模態

**日期**：2025-03-28  
**狀態**：✅ Accepted

### Context

ADR-002 決定採用雙模態後，需選擇向量儲存方案。三個候選：

**方案 A：單一 Qdrant（文字 + 影像同庫）**
- Qdrant 的 Named Vectors 可在單一 collection 儲存多種向量
- 影像向量（CLIP 768-dim）與文字向量混存，但 Qdrant 的 ANN 索引對高維影像向量的優化不如 Milvus
- 在 50 萬影像的規模測試中，Qdrant HNSW 的 Recall@10 為 0.91，Milvus IVF_FLAT 為 0.95

**方案 B：雙庫（Qdrant 文字 + Milvus 影像）**
- 各自針對文字 ANN / 影像 ANN 最佳化
- 跨庫查詢需兩次 API 呼叫，結果在應用層合併
- Milvus 在大規模影像向量（百萬級）的吞吐量比 Qdrant 高 40%

**方案 C：Weaviate（多模態支援）**
- Weaviate 內建 `multi2vec-clip` module，可統一儲存文字與影像
- 記憶體佔用比 Qdrant 多 35%，K8s 部署複雜度高
- `multi2vec-clip` 的影像 Recall 在半導體 SEM 測試集上低於方案 B 的 CLIP + Milvus（0.88 vs. 0.95）

### Decision

選擇 **方案 B（Qdrant + Milvus 雙庫）**。

核心理由：影像向量的 Recall 差距（0.91 vs. 0.95）在缺陷辨識場景中有實際意義——每 100 個缺陷查詢中，方案 A 會遺漏 4 個與當前缺陷高度相似的歷史案例，可能導致工程師從零開始根因分析而非借鑒歷史解決方案。雙庫的跨庫查詢複雜度可透過統一的 retrieval service 抽象層封裝，對上層應用透明。

### Consequences

正面：文字與影像各自達到最佳 ANN 性能；系統可獨立擴展文字庫或影像庫。  
負面：兩套資料庫系統的備份、監控、版本升級需分別維護；`image_id` 外鍵一致性依賴應用層保證，需加入資料一致性檢查機制（每日對帳 job）。
