from fastapi import FastAPI, BackgroundTasks
import asyncio
import requests
import uvicorn

app = FastAPI()

class BotManager:
    def __init__(self):
        self.is_running = False

manager = BotManager()

def send_message(token, channel_id, message):
    url = f"https://discord.com/api/v9/channels/{channel_id}/messages"
    payload = {"content": message}
    headers = {
        "Authorization": token, 
        "Content-Type": "application/json",
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
    }
    try:
        r = requests.post(url, json=payload, headers=headers, timeout=10)
        if r.status_code in [200, 201]:
            print(f"✅ BAŞARILI: Mesaj iletildi. | Token: {token[:10]}...")
        else:
            print(f"❌ HATA ({r.status_code}): {r.text}")
    except Exception as e:
        print(f"🔥 BAĞLANTI HATASI: {e}")

async def run_single_bot(token, channel_id, message, total_delay, start_offset):
    await asyncio.sleep(start_offset)
    while manager.is_running:
        await asyncio.to_thread(send_message, token, channel_id, message)
        await asyncio.sleep(float(total_delay))

@app.get("/")
def home():
    return {"durum": "Asmodeus Render Engine Online", "7/24": "Aktif"}

@app.get("/baslat")
async def baslat(tokens: str, channel: str, message: str, delay: float, background_tasks: BackgroundTasks):
    token_list = [t.strip() for t in tokens.split(",") if t.strip()]
    manager.is_running = True
    total_bots = len(token_list)
    for i, t in enumerate(token_list):
        offset = i * delay
        loop_time = total_bots * delay
        background_tasks.add_task(run_single_bot, t, channel, message, loop_time, offset)
    return {"mesaj": f"{total_bots} Bot Render Üzerinde Başlatıldı!"}

@app.get("/durdur")
def durdur():
    manager.is_running = False
    return {"mesaj": "Durduruldu."}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=10000)
