import discord
from discord.ext import commands
import os
import asyncio
from playwright.async_api import async_playwright

# ------------------- 設定 -------------------
# 環境変数からDiscordボットのトークンを読み込む
# README.mdの指示に従って設定してください
DISCORD_BOT_TOKEN = os.getenv('DISCORD_BOT_TOKEN')

# スクリーンショットを撮るHTMLファイル
HTML_FILE_PATH = 'news_app.html'

# スクリーンショットの解像度
VIEWPORT_WIDTH = 1920
VIEWPORT_HEIGHT = 1080

# ページが完全に読み込まれるのを待つ時間（秒）
# APIからのデータ取得に時間がかかる場合、この値を増やしてください
WAIT_FOR_LOAD = 7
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
        # ユーザーに処理中であることを通知
        processing_message = await ctx.send('ニュースアプリの画面をキャプチャしています...')

        # Playwrightを使用してヘッドレスブラウザを起動
        async with async_playwright() as p:
            browser = await p.chromium.launch()
            page = await browser.new_page()

            # ページの表示領域（解像度）を設定
            await page.set_viewport_size({"width": VIEWPORT_WIDTH, "height": VIEWPORT_HEIGHT})

            # ローカルのHTMLファイルを開く
            absolute_html_path = os.path.abspath(HTML_FILE_PATH)
            await page.goto(f'file://{absolute_html_path}')

            # JavaScriptやAPIの読み込みが完了するまで待機
            await asyncio.sleep(WAIT_FOR_LOAD)

            # スクリーンショットを撮影
            screenshot_path = 'news_capture.png'
            await page.screenshot(path=screenshot_path, full_page=True)

            # ブラウザを閉じる
            await browser.close()
        
        # 撮影した画像をDiscordに送信
        await ctx.send(file=discord.File(screenshot_path))

        # 元の「処理中」メッセージを削除
        await processing_message.delete()

        # 一時的に保存した画像ファイルを削除
        if os.path.exists(screenshot_path):
            os.remove(screenshot_path)

    except Exception as e:
        print(f'エラーが発生しました: {e}')
        await ctx.send('エラーが発生しました。スクリーンショットの取得に失敗しました。')


# ボットの実行
if DISCORD_BOT_TOKEN:
    bot.run(DISCORD_BOT_TOKEN)
else:
    print("エラー: DISCORD_BOT_TOKENが設定されていません。")
    print("README.mdの指示に従って、環境変数を設定してください。")

