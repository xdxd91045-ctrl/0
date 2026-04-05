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
    
    # DISCORD CLOUDFLARE ENGELINI ASMAK ICIN GÜÇLENDİRİLMİŞ HEADERS
    headers = {
        "Authorization": token.strip(),
        "Content-Type": "application/json",
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36",
        "Accept": "*/*",
        "Accept-Language": "tr-TR,tr;q=0.9,en-US;q=0.8,en;q=0.7",
        "Origin": "https://discord.com",
        "Referer": f"https://discord.com/channels/@me/{channel_id}",
        "Sec-Ch-Ua": '"Not A(Brand";v="99", "Google Chrome";v="121", "Chromium";v="121"',
        "Sec-Ch-Ua-Mobile": "?0",
        "Sec-Ch-Ua-Platform": '"Windows"',
        "X-Debug-Options": "bugReporterEnabled",
        "X-Discord-Locale": "tr",
        "X-Super-Properties": "eyJvcyI6IldpbmRvd3MiLCJicm93c2VyIjoiQ2hyb21lIiwiZGV2aWNlIjoiIiwic3lzdGVtX2xvY2FsZSI6InRyIn0="
    }
    
    try:
        # İsteği gönderiyoruz
        r = requests.post(url, json=payload, headers=headers, timeout=15)
        
        if r.status_code in [200, 201]:
            print(f"✅ MESAJ GÖNDERİLDİ | Token: {token[:10]}...")
        elif r.status_code == 403:
            print(f"❌ ENGEL (403): Discord sunucuyu engelledi veya yetki yok. Logları kontrol et.")
        elif r.status_code == 401:
            print(f"❌ YETKİSİZ (401): Token geçersiz veya hatalı.")
        else:
            print(f"⚠️ DURUM ({r.status_code}): {r.text[:100]}")
            
    except Exception as e:
        print(f"🔥 BAĞLANTI HATASI: {e}")

async def run_single_bot(token, channel_id, message, total_delay, start_offset):
    await asyncio.sleep(start_offset)
    while manager.is_running:
        await asyncio.to_thread(send_message, token, channel_id, message)
        await asyncio.sleep(float(total_delay))

@app.get("/")
def home():
    return {"durum": "Asmodeus Cloud Engine Online", "protection_bypass": "Active"}

@app.get("/baslat")
async def baslat(tokens: str, channel: str, message: str, delay: float, background_tasks: BackgroundTasks):
    token_list = [t.strip() for t in tokens.split(",") if t.strip()]
    manager.is_running = True
    total_bots = len(token_list)
    
    for i, t in enumerate(token_list):
        offset = i * delay
        loop_time = total_bots * delay
        background_tasks.add_task(run_single_bot, t, channel, message, loop_time, offset)
    
    print(f"🚀 {total_bots} bot için bulut ateşlemesi yapıldı.")
    return {"mesaj": f"{total_bots} Bot Aktif Edildi!"}

@app.get("/durdur")
def durdur():
    manager.is_running = False
    return {"mesaj": "Tüm işlemler durduruldu."}
