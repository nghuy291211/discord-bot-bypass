import os
import threading
import discord
from discord.ext import commands
import requests
from bs4 import BeautifulSoup
from flask import Flask

# --- 1. PHẦN WEB SERVER GIỮ BOT LUÔN HOẠT ĐỘNG TRÊN RENDER ---
app = Flask('')

@app.route('/')
def home():
    return "Bot Discord Bypass đang hoạt động!"

def run_web():
    app.run(host='0.0.0.0', port=int(os.environ.get('PORT', 8080)))

def keep_alive():
    t = threading.Thread(target=run_web)
    t.start()

# --- 2. PHẦN LOGIC BYPASS LINK ---
def process_bypass(url):
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) '
                      'AppleWebKit/537.36 (KHTML, like Gecko) '
                      'Chrome/120.0.0.0 Safari/537.36'
    }
    try:
        session = requests.Session()
        response = session.get(url, headers=headers, allow_redirects=True, timeout=15)
        
        if response.url != url:
            return response.url
            
        soup = BeautifulSoup(response.text, 'html.parser')
        meta_refresh = soup.find('meta', attrs={'http-equiv': lambda x: x and x.lower() == 'refresh'})
        if meta_refresh:
            content = meta_refresh.get('content', '')
            if 'url=' in content.lower():
                return content.split('url=')[-1].strip('"\'')

        return f"Không thể tự động vượt qua. Link hiện tại: {response.url}"
    except Exception as e:
        return f"Lỗi xử lý: {e}"

# --- 3. PHẦN DISCORD BOT ---
intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix="!", intents=intents)

@bot.event
async def on_ready():
    print(f"Đã đăng nhập thành công: {bot.user}")

@bot.command(name="bypass")
async def bypass(ctx, url: str):
    msg = await ctx.send("⏳ Đang xử lý link trên mây, vui lòng đợi...")
    result = process_bypass(url)
    await msg.edit(content=f"🔗 **Link gốc:**\n{result}")

if __name__ == "__main__":
    keep_alive()  # Khởi chạy server giữ kết nối
    TOKEN = os.environ.get("DISCORD_TOKEN")
    if TOKEN:
        bot.run(TOKEN)
    else:
        print("Lỗi: Chưa thiết lập biến môi trường DISCORD_TOKEN!")
  
