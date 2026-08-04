import os
import threading
import discord
from discord.ext import commands
import requests
from bs4 import BeautifulSoup
from flask import Flask

# --- 1. WEB SERVER GIỮ RENDER LUÔN HOẠT ĐỘNG ---
app = Flask('')

@app.route('/')
def home():
    return "Bot Discord Bypass Link4m đang hoạt động!"

def run_web():
    app.run(host='0.0.0.0', port=int(os.environ.get('PORT', 8080)))

def keep_alive():
    t = threading.Thread(target=run_web)
    t.start()

# --- 2. LOGIC NÂNG CAO ĐỂ XỬ LÝ LINK4M VÀ CÁC TRANG TƯƠNG TỰ ---
def process_bypass(url):
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) '
                      'AppleWebKit/537.36 (KHTML, like Gecko) '
                      'Chrome/122.0.0.0 Safari/537.36',
        'Accept-Language': 'vi-VN,vi;q=0.9,en-US;q=0.8,en;q=0.7',
        'Referer': url
    }
    
    try:
        session = requests.Session()
        
        # Bước 1: Gửi yêu cầu GET đầu tiên để lấy cookie và nội dung trang
        response = session.get(url, headers=headers, allow_redirects=True, timeout=15)
        
        # Nếu đã tự động chuyển hướng thẳng đến link gốc
        if response.url != url and "link4m" not in response.url:
            return response.url
            
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # Bước 2: Tìm kiếm các thẻ Meta Refresh
        meta_refresh = soup.find('meta', attrs={'http-equiv': lambda x: x and x.lower() == 'refresh'})
        if meta_refresh:
            content = meta_refresh.get('content', '')
            if 'url=' in content.lower():
                target_url = content.split('url=')[-1].strip('"\'')
                return target_url

        # Bước 3: Tìm kiếm các form ẩn chứa link đích (Đặc trưng của Link4m / Lins / Ouo)
        forms = soup.find_all('form')
        for form in forms:
            action = form.get('action', '')
            # Lấy các input ẩn chứa dữ liệu chuyển hướng
            inputs = form.find_all('input')
            data = {}
            for inp in inputs:
                if inp.get('name'):
                    data[inp.get('name')] = inp.get('value', '')
            
            if action and action != '#':
                # Gửi request tiếp theo lên form đích ẩn
                post_url = action if action.startswith('http') else response.url.rstrip('/') + '/' + action.lstrip('/')
                post_res = session.post(post_url, data=data, headers=headers, allow_redirects=True, timeout=15)
                if post_res.url != response.url:
                    return post_res.url

        # Bước 4: Quét toàn bộ thẻ script xem có chứa link gốc được giấu dạng chuỗi JSON hoặc biến JS không
        scripts = soup.find_all('script')
        for script in scripts:
            if script.string:
                # Tìm các đoạn gán link hoặc chuyển hướng dạng window.location
                if 'http://' in script.string or 'https://' in script.string:
                    # Lọc sơ bộ các URL bên trong script
                    import re
                    found_urls = re.findall(r'https?://[^\s<>"]+|www\.[^\s<>"]+', script.string)
                    for u in found_urls:
                        if "link4m" not in u and "google" not in u and "cloudflare" not in u:
                            return u

        return f"Không thể tự động vượt qua (Trang yêu cầu xác thực thủ công hoặc Captcha). Link hiện tại: {response.url}"

    except Exception as e:
        return f"Lỗi xử lý: {e}"

# --- 3. DISCORD BOT ---
intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix="!", intents=intents)

@bot.event
async def on_ready():
    print(f"Bot đã đăng nhập thành công: {bot.user}")

@bot.command(name="bypass")
async def bypass(ctx, url: str):
    msg = await ctx.send("⏳ Đang bóc tách link nâng cao, vui lòng đợi...")
    result = process_bypass(url)
    await msg.edit(content=f"🔗 **Link gốc sau khi xử lý:**\n{result}")

if __name__ == "__main__":
    keep_alive()
    TOKEN = os.environ.get("DISCORD_TOKEN")
    if TOKEN:
        bot.run(TOKEN)
    else:
        print("Lỗi: Chưa thiết lập biến môi trường DISCORD_TOKEN!")
