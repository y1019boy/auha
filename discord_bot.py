import discord
from discord.ext import commands
import os
import asyncio
from playwright.async_api import async_playwright
from flask import Flask
from threading import Thread

# ------------------- 設定 -------------------
# 環境変数からDiscordボットのトークンを読み込む
DISCORD_BOT_TOKEN = os.getenv('DISCORD_BOT_TOKEN')

# スクリーンショットを撮るHTMLファイル
HTML_FILE_PATH = 'news_app.html'

# スクリーンショットの解像度
VIEWPORT_WIDTH = 1920
VIEWPORT_HEIGHT = 1080

# ページが完全に読み込まれるのを待つ時間（秒）
WAIT_FOR_LOAD = 7
# -------------------------------------------

# --- Renderで常時起動させるためのWebサーバー機能 ---
app = Flask('')

@app.route('/')
def home():
    return "News Bot is alive!"

def run():
  # Renderが指定するポート、またはローカルテスト用に8080を使用
  port = int(os.environ.get('PORT', 8080))
  app.run(host='0.0.0.0',port=port)

def keep_alive():
    t = Thread(target=run)
    t.start()
# -------------------------------------------


# Botの基本的な設定
intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix='!', intents=intents)

@bot.event
async def on_ready():
    """ボットが起動したときに呼び出される関数"""
    print(f'{bot.user.name} としてログインしました')
    print('------')

@bot.command()
async def news(ctx):
    """
    ニュースアプリのスクリーンショットを撮影してDiscordに投稿するコマンド
    """
    try:
        processing_message = await ctx.send('ニュースアプリの画面をキャプチャしています...')
        async with async_playwright() as p:
            # Renderの環境では--no-sandboxフラグが必要な場合がある
            browser = await p.chromium.launch(args=["--no-sandbox"])
            page = await browser.new_page()
            await page.set_viewport_size({"width": VIEWPORT_WIDTH, "height": VIEWPORT_HEIGHT})
            absolute_html_path = os.path.abspath(HTML_FILE_PATH)
            await page.goto(f'file://{absolute_html_path}')
            await asyncio.sleep(WAIT_FOR_LOAD)
            screenshot_path = 'news_capture.png'
            await page.screenshot(path=screenshot_path, full_page=True)
            await browser.close()
        
        await ctx.send(file=discord.File(screenshot_path))
        await processing_message.delete()
        if os.path.exists(screenshot_path):
            os.remove(screenshot_path)

    except Exception as e:
        print(f'エラーが発生しました: {e}')
        await ctx.send('エラーが発生しました。スクリーンショットの取得に失敗しました。')


# ボットの実行
if DISCORD_BOT_TOKEN:
    keep_alive() # Webサーバーを起動
    bot.run(DISCORD_BOT_TOKEN)
else:
    print("エラー: DISCORD_BOT_TOKENが設定されていません。")
    print("README.mdの指示に従って、環境変数を設定してください。")

