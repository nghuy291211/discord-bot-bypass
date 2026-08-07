import discord
from discord.ext import commands
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
import asyncio
import time
import os

# Cấu hình Bot Discord
intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix="!", intents=intents)

# Cấu hình Chrome dành riêng cho Render
def get_chrome_options():
    chrome_options = Options()
    chrome_options.add_argument("--headless=new") # Bắt buộc chạy ẩn
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("--disable-gpu")
    chrome_options.add_argument("--remote-debugging-port=9222")
    chrome_options.add_argument("--disable-setuid-sandbox")
    chrome_options.binary_location = "/opt/render/project/src/.apt/usr/bin/google-chrome"
    return chrome_options

# Hàm bypass
def bypass_link_sync(url):
    try:
        # Render cài Chrome cố định ở đường dẫn này
        from selenium.webdriver.chrome.service import Service
        service = Service(executable_path="/opt/render/project/src/.apt/usr/bin/chromedriver")
        
        driver = webdriver.Chrome(service=service, options=get_chrome_options())
        driver.get(url)
        
        wait = WebDriverWait(driver, 20)
        
        # Bấm nút Get Link
        btn = wait.until(EC.element_to_be_clickable((By.XPATH, "//a[contains(., 'Get Link') or contains(., 'Lấy Link')] | //button[contains(., 'Get Link') or contains(., 'Lấy Link')]")))
        btn.click()
        time.sleep(4) 
        return driver.current_url
           
    except Exception as e:
        return f"Lỗi Selenium: {str(e)}"
    finally:
        try:
            driver.quit()
        except:
            pass

@bot.event
async def on_ready():
    print(f"Bot {bot.user} đã sẵn sàng!")

@bot.command(name="bypass")
async def bypass(ctx, url: str = None):
    if not url:
        await ctx.send("Vui lòng cung cấp link. Ví dụ: `!bypass https://link4m.org/...`")
        return
        
    msg = await ctx.send("⏳ Đang vượt link... Vui lòng chờ 10 giây.")
    final_link = await asyncio.to_thread(bypass_link_sync, url)
    
    if final_link and "http" in final_link and "link4m.org" not in final_link:
        await msg.edit(content=f"✅ **Thành công! Link đích là:**\n{final_link}")
    else:
        await msg.edit(content=f"❌ **Thất bại!** {final_link}")

# Chạy bot
bot.run("TOKEN")
