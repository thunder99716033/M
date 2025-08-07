import asyncio
import os
from pyrogram import Client, filters
from pytgcalls import PyTgCalls
from pytgcalls.types.input_stream import AudioPiped, InputStream
from pytgcalls.types import Update
from yt_dlp import YoutubeDL
from pyrogram.idle import idle

API_ID = int(os.environ.get("25758343"))
API_HASH = os.environ.get("799f1d18ecf17e69a605bac998dd2a03")
BOT_TOKEN = os.environ.get("8347324211:AAF37JjsplL_-bGqyYLlrCJkFfAxDW7bRqA")
SESSION_STRING = os.environ.get("BQGJCocAw6VxKb7cycI31fFk9HF2mCXFOXjo8WZPiQ2bQUBghWhDIwV1zacFI9uaLCOZaVXrwptSOfrVtRAPaEzKgh3yRUOrGzAXlO4gmlSA0qUgWkBaB9LjcA-qOFLrOquIXwx4qFILO8kjSgWQDGaGK0kL0e6qqKwjV0SpJTenTcmRHgsjJ2Qjc5yhvt-1KGSJvvk7ZoG7xnRC8QHmELvraJ3C2-Ok0i-RYxvMd5sA-HrRkUdv3t3aKp4zZlOrhT3KT8WFGuIw2RZ-bntzZBVefLPtMd_uM-Bu4F0c2vR2wLTKnnyDsX2LWxGy20BHpzPbjVF1h0RVoeMoSGboJ-7_l6kvawAAAAHClaFiAQ")

app = Client("bot", api_id=API_ID, api_hash=API_HASH, bot_token=BOT_TOKEN)
user = Client(session_string=SESSION_STRING, api_id=API_ID, api_hash=API_HASH)
call = PyTgCalls(user)

ydl_opts = {"format": "bestaudio"}

async def download_song(query):
    with YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(f"ytsearch:{query}", download=True)["entries"][0]
        return ydl.prepare_filename(info)

@call.on_stream_end()
async def on_stream_end(_, update: Update):
    await call.leave_group_call(update.chat_id)

# ✅ AUTOMATIC SONG DETECTION FROM TEXT
@app.on_message(filters.text & filters.group & ~filters.command(["pause", "resume", "stop", "skip"]))
async def auto_play(_, msg):
    query = msg.text
    m = await msg.reply("🔍 Searching and downloading...")
    try:
        audio = await download_song(query)
        await call.join_group_call(
            msg.chat.id,
            InputStream(AudioPiped(audio))
        )
        await m.edit(f"▶️ Playing: **{query}**")
    except Exception as e:
        await m.edit(f"❌ Error: {e}")

@app.on_message(filters.command("pause") & filters.group)
async def pause(_, msg):
    await call.pause_stream(msg.chat.id)
    await msg.reply("⏸️ Paused")

@app.on_message(filters.command("resume") & filters.group)
async def resume(_, msg):
    await call.resume_stream(msg.chat.id)
    await msg.reply("▶️ Resumed")

@app.on_message(filters.command("stop") & filters.group)
async def stop(_, msg):
    await call.leave_group_call(msg.chat.id)
    await msg.reply("⏹️ Stopped")

@app.on_message(filters.command("skip") & filters.group)
async def skip(_, msg):
    await call.leave_group_call(msg.chat.id)
    await msg.reply("⏭️ Skipped")

async def main():
    await user.start()
    await app.start()
    await call.start()
    print("✅ Bot is running...")
    await idle()

asyncio.run(main())