# Telegram Kanal Video Toplayıcı v12 - Termux
# CHUNK YOK AMA HIZ MAKSİMUM!

import os
import asyncio
from telethon import TelegramClient
from telethon.sessions import MemorySession
import re
import time

# RENKLER
class Colors:
    HEADER = '\033[95m'
    OKBLUE = '\033[94m'
    OKGREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    ENDC = '\033[0m'

# KLASÖR
DOWNLOAD_PATH = "/storage/emulated/0/Download/telegram termux video"
os.makedirs(DOWNLOAD_PATH, exist_ok=True)

CONFIG_FILE = "config.txt"

def banner():
    print(Colors.HEADER + """
╔═══════════════════════════════════════════════════════════╗
║   〖دوکان سمیع الله دلسوزょ〗 KANAL VİDEO TOPLAYICI v12    ║
╚═══════════════════════════════════════════════════════════╝
""" + Colors.ENDC)
    print(Colors.OKGREEN + "   → MAKSİMUM HIZ! (Telethon güncel)" + Colors.ENDC)

# CONFIG
def load_config():
    if os.path.exists(CONFIG_FILE):
        with open(CONFIG_FILE, 'r') as f:
            lines = f.read().strip().split('\n')
            if len(lines) >= 2:
                try:
                    return int(lines[0]), lines[1]
                except: pass
    return None, None

def save_config(api_id, api_hash):
    with open(CONFIG_FILE, 'w') as f:
        f.write(f"{api_id}\n{api_hash}")

api_id, api_hash = load_config()
if not api_id or not api_hash:
    api_id = int(input(Colors.WARNING + "API ID: " + Colors.ENDC))
    api_hash = input(Colors.WARNING + "API Hash: " + Colors.ENDC)
    save_config(api_id, api_hash)
else:
    print(Colors.OKGREEN + f"API yüklendi: {api_id}" + Colors.ENDC)

# HIZLI TELEGRAM CLIENT
client = TelegramClient(
    MemorySession(),
    api_id, api_hash,
    request_retries=20,
    connection_retries=20,
    retry_delay=3,
    timeout=120,
    flood_sleep_threshold=120,
    device_model="Termux",
    system_version="1.0",
    app_version="12.0",
    lang_code="tr",
    system_lang_code="tr"
)

async def login():
    await client.start()
    if await client.is_user_authorized():
        print(Colors.OKGREEN + "Giriş yapıldı!" + Colors.ENDC)
    else:
        print(Colors.WARNING + "İlk giriş..." + Colors.ENDC)
        phone = input(Colors.WARNING + "Telefon (+90...): " + Colors.ENDC)
        await client.send_code_request(phone)
        code = input(Colors.WARNING + "Kod: " + Colors.ENDC)
        try:
            await client.sign_in(phone, code)
        except:
            pwd = input(Colors.WARNING + "2FA Şifre: " + Colors.ENDC)
            await client.sign_in(password=pwd)
        print(Colors.OKGREEN + "Giriş tamam!" + Colors.ENDC)

# HIZLI İLERLEME
def human_bytes(b):
    return f"{b / 1024 / 1024:.1f} MB"

async def progress_callback(current, total, filename, start_time):
    percent = current / total
    bar = "█" * int(20 * percent) + "░" * (20 - int(20 * percent))
    speed = current / (time.time() - start_time) / 1024 / 1024
    eta = (total - current) / (current / (time.time() - start_time)) if current > 0 else 0
    downloaded = human_bytes(current)
    size = human_bytes(total)
    print(f"\r{Colors.OKGREEN}[HIZLI] {bar} {percent*100:5.1f}% | {speed:6.2f} MB/s | {eta:4.0f}s | {downloaded}/{size} → {filename[:30]}{Colors.ENDC}", end="", flush=True)

# HIZLI İNDİRME (CHUNK'SUZ AMA GÜÇLÜ)
async def fast_download(message, filepath):
    attempt = 0
    while True:
        attempt += 1
        try:
            start_time = time.time()
            # CHUNK YOK → Telethon kendi optimize eder
            await client.download_media(
                message,
                filepath,
                progress_callback=lambda c, t: progress_callback(c, t, os.path.basename(filepath), start_time)
            )
            print(f"\n{Colors.OKGREEN}   İndirildi!{Colors.ENDC}")
            return True
        except Exception as e:
            if "Timeout" in str(e):
                print(f"\n{Colors.WARNING}   Timeout! {attempt}. deneme... 8 sn...{Colors.ENDC}")
                await asyncio.sleep(8)
            elif "Request was unsuccessful" in str(e):
                print(f"\n{Colors.WARNING}   Bağlantı! {attempt}. deneme... 12 sn...{Colors.ENDC}")
                await asyncio.sleep(12)
            else:
                print(f"\n{Colors.FAIL}   Hata: {e} → Atlanıyor!{Colors.ENDC}")
                return False

async def download_from_channel():
    channel_input = input(Colors.WARNING + "Kanal linki: " + Colors.ENDC).strip()

    try:
        if channel_input.startswith("https://t.me/+"):
            entity = await client.get_entity(channel_input)
        else:
            if channel_input.startswith("http"):
                match = re.search(r't\.me/([a-zA-Z0-9_]+)', channel_input)
                channel_input = match.group(1) if match else channel_input
            if not channel_input.startswith("@"):
                channel_input = "@" + channel_input
            entity = await client.get_entity(channel_input)
        print(Colors.OKBLUE + f"Kanal: {getattr(entity, 'title', 'Özel Kanal')}" + Colors.ENDC)
    except Exception as e:
        print(Colors.FAIL + f"Kanal bulunamadı: {e}" + Colors.ENDC)
        return

    prefix = "〖دوکان سمیع الله دلسوزょ〗 "
    count = skipped = 0

    print(Colors.WARNING + "\nVideolar HIZLI indiriliyor...\n" + Colors.ENDC)

    async for message in client.iter_messages(entity, limit=None):
        if message.video:
            count += 1
            desc = (message.message or "NoDesc")[:50].replace("\n", " ").replace("/", "_")
            safe_desc = re.sub(r'[<>:"|?*\\]', '', desc)
            filename = f"{prefix}{safe_desc}.mp4"
            filepath = os.path.join(DOWNLOAD_PATH, filename)

            if os.path.exists(filepath):
                print(Colors.OKBLUE + f"[{count}] Zaten var → {filename}" + Colors.ENDC)
                continue

            print(Colors.OKGREEN + f"[{count}] Hızlı İndiriliyor → {filename}" + Colors.ENDC)
            if not await fast_download(message, filepath):
                skipped += 1
            else:
                print(Colors.OKGREEN + f"   Tamamlandı!{Colors.ENDC}")
        
        await asyncio.sleep(1)

    print(Colors.HEADER + f"\nTAMAM! {count} video, {skipped} atlandı." + Colors.ENDC)
    print(Colors.OKBLUE + f"   Videolar: {DOWNLOAD_PATH}" + Colors.ENDC)

async def main():
    banner()
    await login()
    while True:
        print(Colors.HEADER + "\n〖دوکان سمیع الله دلسوزょ〗 MENÜ" + Colors.ENDC)
        print("1. Hızlı İndir")
        print("2. Çıkış")
        choice = input(Colors.WARNING + "Seçim: " + Colors.ENDC)
        if choice == "1":
            await download_from_channel()
        elif choice == "2":
            break

asyncio.run(main())
