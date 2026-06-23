import os
import urllib.parse
import urllib.request
import re
import discord
from discord.ext import commands
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from bs4 import BeautifulSoup

# ========================================================
# ⚙️ 核心憑證設定區 (請在此處填入你的兩個金鑰)
# ========================================================
os.environ["GOOGLE_API_KEY"] = "AQ.Ab8RN6KfXcmuwMriJiQAE3PJYp_orgdNrtxhOaZi-EI9Esx_Ew"
DISCORD_TOKEN = "MTUxNzUxMDQzNjM5MDY5OTEwOA.GEDV9S.hBIvLYD6ncjZtRJqMeRUFpSkTxM6LWevYSOA2o"
# ========================================================

# 1. 強制開啟 Discord 機器人所有通訊權限
intents = discord.Intents.all()
bot = commands.Bot(command_prefix="!", intents=intents)

# 2. 初始化 免費的 Gemini API 大腦 (使用 2026 最穩定的 2.5 版本模型)
llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash", temperature=0.3)

# 3. 🌐【動態網路抓取模組】：同時抓取網頁、圖片、影片
def dynamic_network_search(query: str):
    encoded_query = urllib.parse.quote(f"{query} 健身")
    headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'}
    
    web_text = "未找到即時網頁情報。"
    img_url = None
    vid_url = None

    # --- (A) 抓取即時網頁文字 ---
    try:
        url = f"https://html.duckduckgo.com/html/?q={encoded_query}"
        req = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(req, timeout=5) as response:
            html = response.read().decode('utf-8')
            soup = BeautifulSoup(html, 'html.parser')
            results = [a.get_text() for a in soup.find_all('a', class_='result__snippet')[:3]]
            if results: web_text = "\n".join(results)
    except Exception: pass

    # --- (B) 抓取網路上第一張相關圖片網址 ---
    try:
        # 請求 DuckDuckGo 圖片搜尋的網頁
        img_search_url = f"https://images.search.yahoo.com/search/images?p={encoded_query}"
        req = urllib.request.Request(img_search_url, headers=headers)
        with urllib.request.urlopen(req, timeout=5) as response:
            html = response.read().decode('utf-8')
            # 用正則表達式快速抓取圖片連結
            links = re.findall(r'imgurl="([^"]+)"', html)
            if links: img_url = links[0]
    except Exception: pass

    # --- (C) 抓取網路上第一支相關影片網址 ---
    try:
        # 請求 YouTube 搜尋
        yt_search_url = f"https://www.youtube.com/results?search_query={encoded_query}"
        req = urllib.request.Request(yt_search_url, headers=headers)
        with urllib.request.urlopen(req, timeout=5) as response:
            html = response.read().decode('utf-8')
            # 抓取 YouTube 影片 ID
            video_ids = re.findall(r"watch\?v=([a-zA-Z0-9_-]{11})", html)
            if video_ids: vid_url = f"https://www.youtube.com/watch?v={video_ids[0]}"
    except Exception: pass

    return web_text, img_url, vid_url

# 4. 🧠 AI 鋼鐵健身教練 Prompt
system_instruction = (
    "你是一位精通運動生理學與營養學的「AI 鋼鐵健身教練」。\n"
    "你的任務是協助學員解答減脂瘦身、增肌菜單、蛋白質代謝或重量訓練姿勢等問題。\n\n"
    "⚠️【規則】\n"
    "1. 請務必使用【繁體中文 (台灣)】回答學員。\n"
    "2. 回答時請條理分明，善用 Discord 的 Markdown 語法（例如：**粗體**標題、`數字區塊`）。\n"
    "3. 內容請精簡扼要，直擊核心，切勿長篇大論。\n\n"
    "以下是幫學員搜尋到的最新即時健美與營養學參考資料：\n"
    "{search_results}"
)

prompt = ChatPromptTemplate.from_messages([
    ("system", system_instruction),
    ("human", "{user_question}")
])

chain = prompt | llm | StrOutputParser()

@bot.event
async def on_ready():
    print(f"==================================================")
    print(f"💪 AI 鋼鐵健身教練 (全網路動態圖文版) 已成功上線！")
    print(f"目前登入身份：{bot.user.name}")
    print(f"==================================================")

@bot.event
async def on_message(message):
    if message.author == bot.user:
        return

    print(f"📡 終端機收到學員提問：{message.content}")

    async with message.channel.typing():
        try:
            # 呼叫強大的動態搜尋引擎，同時抓取文字、圖片網址、影片網址
            print(f"🔍 正在全網路檢索圖文與影片：{message.content} ...")
            web_text, img_url, vid_url = dynamic_network_search(message.content)
            
            # 讓 Gemini 處理文字回答
            ai_response = chain.invoke({
                "search_results": web_text,
                "user_question": message.content
            })
            
            # 🎯 拼裝最終的 Discord 訊息
            final_response = ai_response
            
            if vid_url:
                final_response += f"\n\n🎬 **教練幫你找的推薦教學影片：**\n{vid_url}"
            if img_url:
                final_response += f"\n\n🖼️ **網路即時範例圖片：**\n{img_url}"
            
            # 安全字數防爆
            if len(final_response) > 1950:
                final_response = final_response[:1900] + "\n\n……(⚖️ 因訊息字數限制已自動切片)……"
            
            # 回傳給 Discord
            await message.reply(final_response)
            
        except Exception as e:
            await message.reply(f"⚠️ 核心模組異常，錯誤原因：{str(e)}")

# 啟動機器人
bot.run(DISCORD_TOKEN)