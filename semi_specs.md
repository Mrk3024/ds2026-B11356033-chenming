# 規格說明書 — 半導體製程知識 RAG 系統

**版本**：v1.0.0  
**日期**：2025-Q2  
**領域**：半導體製程工程（Semiconductor Process Engineering）

---

## 1. 系統定位

本系統以製程 SOP、設備手冊、缺陷分析報告（FAR）及學術論文為知識基底，輔助製程工程師在面對良率異常（Yield Loss）或製程漂移（Process Drift）時，快速定位根因、比對歷史缺陷模式、並生成具備文獻依據的製程改善建議。系統同時支援文字查詢與 SEM 影像反查（以圖搜知識）。

---

## 2. 資料規格

### 2.1 資料來源與分類等級

| 來源 | 格式 | 機密等級 | 更新頻率 |
|---|---|---|---|
| 製程 SOP / Recipe 文件 | PDF, DOCX | Confidential | 版本更新觸發 |
| 設備手冊（Lam、AMAT、ASML） | PDF, HTML | Internal | 季更 |
| 缺陷分析報告（FAR） | PDF, 含 SEM 影像 | Confidential | 每案完成後 |
| 良率資料（WAT / CP / FT） | CSV, 結構化 | Highly Confidential | 每 lot 完成後 |
| IEEE / ACS 論文 | PDF | Public | 月更 |
| SEMI 標準文件 | PDF | Public | 年更 |
| 內部工程 wiki | Markdown | Internal | 持續更新 |

**機密分級**影響 RAG 生成時的輸出可見性：Confidential 及以上等級的文件僅能被具備相應權限的使用者查詢，並在回應中標記資訊來源等級。

### 2.2 Chunking Strategy

半導體知識文件的切分策略需同時處理**文字語料**與**表格式製程參數**，採用**混合切分模式**：

**文字段落（Prose Chunks）**
- 目標長度：256 tokens（±20%），以句子邊界切分
- 重疊：48 tokens
- 工具：`spaCy en_core_sci_sm` + 自訂半導體術語詞庫（包含 CMP、ALD、PECVD、DUV、EUV、GAA 等縮寫的邊界規則）

**表格式製程參數（Parameter Table Chunks）**
- 整表保留為單一 chunk，不跨行切分
- 表格轉換為結構化 JSON 後嵌入（欄位名稱 + 數值 + 單位）
- 額外儲存原始 Markdown 表格供生成時回傳原文

**SEM / TEM 影像**
- 影像本體以 CLIP ViT-L/14 嵌入，存入 Milvus（影像向量）
- 影像對應的圖說（Caption）與 FAR 文字段落共同嵌入 Qdrant（文字向量）
- 兩者以 `image_id` 關聯，命中文字段落時可回取影像

**禁止切分點**（跨這些邊界絕不截斷）：
- 製程參數列（如 `Temperature: 350°C ± 5°C`）
- 化學反應式（如 `SiH₄ + 2H₂O → SiO₂ + 4H₂`）
- 設備 ID + 對應參數的配對描述

**元資料欄位（per chunk）**：

```json
{
  "source_type": "FAR",
  "doc_id": "FAR-2025-0312",
  "process_node": "N3",
  "process_step": "CMP",
  "equipment_model": "Mirra Mesa 300",
  "defect_type": "scratch",
  "classification": "Confidential",
  "image_ids": ["sem_0312_001", "sem_0312_002"],
  "chunk_type": "prose",
  "chunk_index": 4,
  "parent_id": "FAR-2025-0312_p2"
}
```

---

## 3. 嵌入模型規格

### 3.1 文字 Dense Embedding：MatSciBERT

| 參數 | 值 |
|---|---|
| 模型 | `m3rg-iitd/matscibert` |
| 向量維度 | 768-dim |
| 最大輸入長度 | 512 tokens |
| 訓練語料 | 材料科學 + 半導體製程文獻 |
| 特點 | 化學式、製程縮寫的語義捕捉能力顯著優於通用模型 |

### 3.2 影像 Embedding：CLIP ViT-L/14

| 參數 | 值 |
|---|---|
| 模型 | `openai/clip-vit-large-patch14` |
| 向量維度 | 768-dim |
| 輸入 | SEM / TEM / AFM 影像（512×512 → 224×224 resize） |
| 用途 | 以圖搜知識：上傳當前晶圓缺陷 SEM → 找歷史相似缺陷案例 |

### 3.3 稀疏編碼：BM25（製程術語詞庫強化）

標準 BM25 搭配**半導體術語展開表**（synonym expansion）：
- `CMP` ↔ `Chemical Mechanical Planarization` ↔ `拋光`
- `EUV` ↔ `Extreme Ultraviolet Lithography` ↔ `極紫外光微影`
- `N3` ↔ `3nm` ↔ `3 nanometer process node`

---

## 4. 向量資料庫拓撲

採用**雙資料庫架構**，針對文字與影像向量的不同特性分開最佳化：

**Qdrant（文字 + 製程參數）**
```
Collection: process_chunks_v1
  ├── vectors:
  │   ├── dense  (MatSciBERT, 768-dim, Cosine)
  │   └── sparse (BM25, vocab-dim)
  ├── payload: <metadata above>
  └── index: HNSW (m=16, ef_construction=128)
```

**Milvus（影像向量）**
```
Collection: sem_images_v1
  ├── vectors: CLIP 768-dim (IP)
  ├── fields: image_id, doc_id, process_step, defect_type, classification
  └── index: IVF_FLAT (nlist=1024, nprobe=64)
```

Milvus 選 IVF_FLAT 而非 HNSW 的原因：SEM 影像相似度搜尋的 recall 要求高於延遲要求（工程師可接受 500ms 回傳），而 IVF_FLAT 在 recall@10 上比 HNSW 高 2–3%。

---

## 5. 製程知識圖譜（Process Graph）

在 Hybrid Search 基礎上額外整合**製程步驟圖譜**，用 Neo4j 存儲：

```
節點類型：Process Step、Equipment、Chemical、Defect Type、Root Cause
關係類型：PRECEDES、USES_EQUIPMENT、INTRODUCES_CHEMICAL、
          CAUSES_DEFECT、HAS_ROOT_CAUSE
```

當查詢涉及跨製程步驟推理（如「CMP 的壓力設定異常是否會影響後續 CVD 的薄膜均勻性？」），圖譜遍歷補充 2 跳鄰節點的相關文件，擴充候選集。

---

## 6. IP 機密管控層

在 Reranker 輸出後、LLM Prompt 組裝前，插入**IP 管控過濾器**：

1. **使用者權限驗證**：對照 LDAP / SSO 的使用者角色，確認其可讀取的機密等級
2. **文件過濾**：移除超過使用者權限的文件（例如：外部協力廠商只能看 Public + Internal，不能看 Confidential）
3. **數值遮罩**（選配）：Highly Confidential 文件中的精確製程數值以範圍值替換（`350°C ± 5°C` → `350–360°C 區間`）後方可注入 Prompt

---

## 7. 性能指標

| 指標 | 目標值 | 備註 |
|---|---|---|
| 端到端延遲（文字查詢, p95） | ≤ 4 秒 | 含製程圖譜遍歷 |
| 端到端延遲（影像反查, p95） | ≤ 5 秒 | 含 CLIP 推理 + Milvus 查詢 |
| 文字 Recall@5 | ≥ 0.85 | 以工程師標注測試集評測 |
| 影像 Recall@5（缺陷相似度） | ≥ 0.78 | 以 FAR 案例對應正解評測 |
| 製程參數幻覺率 | ≤ 0.5% | 人工抽樣 200 筆 / 月 |
| IP 管控誤放行率 | 0% | 零容忍，每次部署前全量測試 |

---

## 8. 評估機制（TruLens + 人工稽核）

採用 **TruLens** 進行自動評估，搭配每月人工製程工程師稽核：

| 指標 | 定義 | 目標 |
|---|---|---|
| **Groundedness** | 生成內容有無超出檢索文件範圍 | ≥ 0.90 |
| **Context Relevance** | 檢索文件是否切合查詢 | ≥ 0.82 |
| **Answer Relevance** | 回應是否直接回答工程師問題 | ≥ 0.85 |
| **Parameter Accuracy** | 製程數值與原文件的一致性 | ≥ 0.97 |

**Parameter Accuracy** 是半導體領域特有的額外指標，透過正則表達式抽取回應中的數值，與原始文件比對，任何超出 ±10% 容忍範圍的數值差異均記為錯誤。

---

## 9. Prompt 模板

```
[System]
你是半導體製程工程助理。請依據以下製程文件片段回答工程問題。
規則：
- 每個製程建議必須引用來源文件（[文件 N]）
- 製程參數（溫度、壓力、流量）必須與原文完全一致，不得推算或插值
- 若現有文件無足夠依據，明確說明「需進一步實驗驗證」
- 不得揭露超出使用者權限等級（{user_clearance_level}）的資訊

[Retrieved Context]
{top_k_documents}  ← IP 管控後 Top-K 文件

[User Query]
{engineer_question}

[Response Format]
根因分析：...（依據：[文件 N]）
建議製程調整：
  1. {步驟}（參數：{value}，依據：[文件 N]）
需進一步確認：...
```
