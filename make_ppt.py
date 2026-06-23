import os
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN

def create_presentation():
    prs = Presentation()
    # 設定為 16:9 寬螢幕比例
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank_layout = prs.slide_layouts[6] # 使用空白版面，完全自主排版

    # 定義鋼鐵健身教練的科技灰與螢光綠配色
    BG_COLOR = RGBColor(30, 30, 30)      # 深科技灰
    TEXT_MAIN = RGBColor(255, 255, 255)  # 純白文字
    TEXT_HIGHLIGHT = RGBColor(57, 255, 20) # 螢光綠
    TEXT_MUTED = RGBColor(180, 180, 180) # 灰字

    slides_content = [
        {
            "title": "01｜Discord 增肌減脂與精準營養 RAG 智慧助理",
            "subtitle": "以 Web Scraping、RAG 與 Discord Bot 建立智慧健身管理平台",
            "bullets": [
                "輔助學員運動處方、熱量赤字管理與多模態通關技巧",
                "學生：林永富 ｜ 學號：B11356033 ｜ 指導教授：余駿瑜 教授",
                "專案代碼庫：github.com/your-username/fitness-agent-bot"
            ]
        },
        {
            "title": "02｜專題動機與背景 (Background)",
            "subtitle": "解決熱量管理、訓練規劃、補充劑安全與過度訓練監測問題",
            "bullets": [
                "傳統靜態問答盲區：傳統系統僅能應付靜態數據，無法應對近年日新月異的科學健身論點。",
                "熱量赤字動態調控 (Caloric Deficit Checking)：牽涉學員當下體脂肪與基礎代謝，拒絕一招半式。",
                "連續每日時序管理 (Time-series Tracking)：學員疲勞度、每日蛋白質攝取、睡眠時間的時序動態趨勢。",
                "生理空間/動作特異性 (Spatial & Kinetic Context)：不同訓練動作對應特定的物理發力空間與安全規範。",
                "食安與高劑量風險攔截 (Metabolic Warning)：超量補充劑（如高劑量興奮劑、不當斷食）的動態攔截。"
            ]
        },
        {
            "title": "03｜系統架構圖 (System Architecture)",
            "subtitle": "核心流水線：Discord → Intent Router → Skills → Dynamic RAG → Gemini LLM → Discord",
            "bullets": [
                "Discord Bot 前端：即時監聽學員口語或文字提問（例如：『我今天練深蹲但下背酸』）。",
                "Intent Router (意圖分流器)：智慧識別屬於姿勢查詢、用藥補充劑或異常疲勞事件。",
                "核心 Skills 處理矩陣：Kinetic Context Loader (動作發力)、Nutrition Extractor (營養熱量擷取)。",
                "Dynamic Multi-Modal RAG：利用純 Python 原生網路請求（Urllib+BS4）進行混合檢索比對。",
                "大腦融合與產出：透過 LangChain LCEL 管道結合 Gemini LLM 輸出草稿與風險提醒 (Alert)。"
            ]
        },
        {
            "title": "04｜時空多維度知識切塊 (Spatial & Chunking)",
            "subtitle": "結合 Temporal 與 Spatial Metadata 提升檢索精度，捨棄傳統字數切塊",
            "bullets": [
                "橫軸 (時間/時序維度 Temporal Axis)：減脂初期 ➔ 平台期 ➔ 停滯調整期 ➔ 賽前/突破期。",
                "縱軸 (空間/解剖維度 Spatial Axis)：核心管制區（心肺） ➔ 主要肌群區（胸背腿） ➔ 末端發力區。",
                "Metadata 強制過濾機制：系統中內嵌 Metadata 標籤，例如 {'stage': 'plateau', 'zone': 'lower_body'}。",
                "核心技術亮點：透過標籤建立 Hard Filter，讓 RAG 完美對齊學員當下的減脂階段與解剖空間，消除幻覺。"
            ]
        },
        {
            "title": "05｜場景一實測：每日餐飲與訓練紀錄",
            "subtitle": "每日紀錄營養攝取、水分、心率與體重趨勢分析",
            "bullets": [
                "學員情境：『教練，我減脂進行到第 15 天，今天體重掉 0.5 公斤，吃了 4 顆蛋、一塊雞胸肉、喝水 1.2 公升，早上空腹心率 81 下。』",
                "系統處理流程：Intent Router 觸發 extractor 技能，載入學員歷史趨勢並動態檢索科學規範。",
                "每日精準體態管理紀錄草稿：減脂日齡：15天 ｜ 體重變化：-0.5kg ｜ 蛋白質：45g (偏低) ｜ 水分：1.2L (嚴重不足)。",
                "⚠️ 異常預警：空腹心率 81 下偏高（規範建議 60-70），提示可能有過度訓練 (Overtraining) 或脫水風險。",
                "▲ 缺漏欄位提醒：學員今日未紀錄蔬菜攝取（膳食纖維）。"
            ]
        },
        {
            "title": "06｜場景二實測：過量補充劑合規預警",
            "subtitle": "咖啡因與氮泵超量偵測與風險攔截",
            "bullets": [
                "學員情境：『教練，我下週二要參加健美測量，今天想為了衝力量一口氣喝 4 份氮泵可以嗎？』",
                "系統處理流程：Intent Router 觸發 safety_check 技能，抓取學員體重及每日已攝取之興奮劑總量。",
                "🚨 高風險阻斷攔截 (Alert)：距離測量僅剩 7 天，單次服用 4 份氮泵將導致興奮劑嚴重超標，違反心血管安全規範，恐引發心悸與血壓暴增。",
                "系統動作：強制中斷通用回答，立刻跳出紅色高警報提示，並指示學員安全攝取上限（建議不超過 1-2 份）。",
                "資料來源：ISSN 國際運動營養學會安全規範指南。"
            ]
        },
        {
            "title": "07｜場景三實測：訓練安全分析 (Kinetic RAG)",
            "subtitle": "硬舉、深蹲等動作之關節與核心保護",
            "bullets": [
                "學員情境：『教練，我今天練六角槓硬舉，拉到第 3 組 100 公斤時，感覺腰椎有不正常壓縮感，幫我看一下。』",
                "系統處理流程：Intent Router 觸發 injury_prevention 技能，根據解剖空間標籤動態檢索硬舉的下背剪力規範。",
                "運動安全與核心力學紀錄表：訓練動作：六角槓硬舉 ｜ 重量：100kg ｜ 核心狀態：腰椎代償性壓縮。",
                "🎬 多模態影音動態附贈：系統即時上網爬取最相關的教學影片與發力軌跡圖，直接在 Discord 展開播放器。",
                "💡 補充提示：請確認是否出現骨盆後傾 (Butt Wink)，若有，需追加核心抗伸展訓練紀錄。"
            ]
        },
        {
            "title": "08｜場景四實測：過度訓練偵測",
            "subtitle": "疲勞累積、恢復能力與異常症狀分析",
            "bullets": [
                "學員情境：『教練，我連續兩天肌肉酸痛到無法入睡、甚至小便呈現深茶色，產出力竭，該怎麼處理？』",
                "系統處理流程：Context Loader 偵測歷史疲勞連續攀升，RAG 比對極端運動傷害規範（橫紋肌溶解症）。",
                "🚨 橫紋肌溶解高風險警告：疑似急性過度訓練引發之橫紋肌溶解症前兆！系統觸發 Safety Boundary 醫療邊界保護，拒絕提供運動診斷。",
                "系統動作：指示學員立即前往醫院就醫掛急診，並自動生成『罹病與生理異常表現報告草稿』供醫護人員查核。"
            ]
        },
        {
            "title": "09｜實機操作與資料流 (The Live Dashboard)",
            "subtitle": "Discord 對話轉換為結構化資料，釋放使用者勞動力",
            "bullets": [
                "資料庫關聯鏈結 (Relational Schema)：fitness_batches (個人目標批次) ➔ daily_nutrition_records (時序表) ➔ event_drafts (風險與訓練草稿)。",
                "技術成果說明：當學員口述『記錄今天服用第一劑乳清與增肌補充劑』時，後端會自動完成斷句、語意結構化，並透過關聯式與向量混合儲存直接寫入資料庫。"
            ]
        },
        {
            "title": "10｜專案貢獻與技術實作總覽 (Contributions)",
            "subtitle": "核心技術模組：Intent Router、Nutrition Extractor、Metabolic Checker",
            "bullets": [
                "</> 核心技術實作：自主開發三大技能，捨棄第三方套件改用純 Python 原生寫出多路異步網頁與多模態圖影解構器，實作 2000 字流星盾安全切片。",
                "📚 知識庫建置：彙整國際運動醫學會與中華民國膳食營養規範，設計生產階段、生理安全、過量風險專用 Schema 與 Metadata。",
                "💎 價值產出：成功將健身社群的口語巡檢轉化為標準化營養履歷草稿，實現無縫攔截高風險補充劑過量與異常疲勞通報。"
            ]
        },
        {
            "title": "11｜未來展望 (Future Outlook)",
            "subtitle": "核心擴充元件：IoT、Computer Vision、GraphRAG",
            "bullets": [
                "硬體整合 (IoT Integration)：未來串接智慧穿戴裝置（Apple Watch / Garmin），自動獲取學員即時心率與睡眠時間，實現 100% 自動化記錄。",
                "影像辨識 (Computer Vision)：導入鏡頭與 OpenPose 姿勢辨識，自動判定學員深蹲角度與動作代償異常。",
                "知識擴充 (GraphRAG)：導入知識圖譜，強化運動疾病、藥物成分、訓練批次與歷史紀錄之間的深度關聯查詢。",
                "🎯 終極定位：本系統不取代專業醫生與實體健身教練，而是成為學員對抗繁瑣營養計算與運動受傷風險的智慧安全樞紐。"
            ]
        }
    ]

    for slide_data in slides_content:
        slide = prs.slides.add_slide(blank_layout)
        
        # 繪製深科技灰背景
        background = slide.background
        fill = background.fill
        fill.solid()
        fill.fore_color.rgb = BG_COLOR

        # 1. 寫入大標題
        txBox = slide.shapes.add_textbox(Inches(0.5), Inches(0.4), Inches(12.333), Inches(1.0))
        tf = txBox.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.text = slide_data["title"]
        p.font.size = Pt(32)
        p.font.bold = True
        p.font.color.rgb = TEXT_HIGHLIGHT
        p.font.name = "Microsoft JhengHei"

        # 2. 寫入副標題
        txBox_sub = slide.shapes.add_textbox(Inches(0.5), Inches(1.3), Inches(12.333), Inches(0.6))
        tf_sub = txBox_sub.text_frame
        tf_sub.word_wrap = True
        p_sub = tf_sub.paragraphs[0]
        p_sub.text = slide_data["subtitle"]
        p_sub.font.size = Pt(18)
        p_sub.font.color.rgb = TEXT_MUTED
        p_sub.font.name = "Microsoft JhengHei"

        # 3. 寫入條列式內文
        txBox_body = slide.shapes.add_textbox(Inches(0.5), Inches(2.2), Inches(12.333), Inches(4.2))
        tf_body = txBox_body.text_frame
        tf_body.word_wrap = True
        
        for i, bullet_text in enumerate(slide_data["bullets"]):
            if i == 0:
                p_body = tf_body.paragraphs[0]
            else:
                p_body = tf_body.add_paragraph()
            p_body.text = "• " + bullet_text
            p_body.font.size = Pt(16)
            p_body.font.color.rgb = TEXT_MAIN
            p_body.font.name = "Microsoft JhengHei"
            p_body.space_after = Pt(14)

        # 4. 寫入固定底標數據流元件 (與美化版一致)
        txBox_footer = slide.shapes.add_textbox(Inches(0.5), Inches(6.8), Inches(12.333), Inches(0.4))
        tf_footer = txBox_footer.text_frame
        p_foot = tf_footer.paragraphs[0]
        p_foot.text = "Discord AI Coach  |  使用者提問 ⬇ RAG 檢索 ⬇ 智慧回覆  |  林永富 ｜ B11356033 ｜ 余駿瑜教授"
        p_foot.font.size = Pt(11)
        p_foot.font.color.rgb = TEXT_MUTED
        p_foot.font.name = "Microsoft JhengHei"
        p_foot.alignment = PP_ALIGN.CENTER

    output_filename = "Discord_Fitness_RAG_最終完成版.pptx"
    prs.save(output_filename)
    print(f"==================================================")
    print(f"🎉 簡報生成成功！檔案名稱：{output_filename}")
    print(f"請直接在你的資料夾裡雙擊打開它並另存成 PDF 繳交！")
    print(f"==================================================")

if __name__ == "__main__":
    create_presentation()