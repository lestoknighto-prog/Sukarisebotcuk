import asyncio, os, random, threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from bot import Bot
from models import Location, User

class Ping(BaseHTTPRequestHandler):
    def do_GET(self): self.send_response(200); self.end_headers(); self.wfile.write(b"OK")
    def log_message(self, *a): pass

threading.Thread(target=lambda: HTTPServer(("0.0.0.0", int(os.environ.get("PORT", 10000))), Ping).serve_forever(), daemon=True).start()

# Çarkı çevirme yetkisi olanlar (küçük harfle yaz)
YETKILILER = ["alo911", "goktug"]
ODA_ID = "room-928c7e16d6920c51"
API_TOKEN = "srbot_756d866a53f029a50878dc3073f375a1c90261aebc88b4994a4ca20d2e63a63b"

# True = Sadece YETKILILER (!çark) yazabilir | False = Odadaki herkes yazabilir
SADECE_YETKILILER = True

class BenimBotum(Bot):
    def __init__(self):
        super().__init__()
        self.oda = {}
        self.donuyor = False

    async def on_start(self, sm):
        await self.api.chat("🎡✨ ÇARK BOTU AKTİF! Çekiliş başlatmak için !çark yazın! ✨🎡")

    async def on_user_join(self, user: User, pos: Location):
        self.oda[user.username.lower()] = user.username

    async def on_user_leave(self, user: User):
        self.oda.pop(user.username.lower(), None)

    async def on_chat(self, user: User, message: str):
        self.oda[user.username.lower()] = user.username
        cmd = message.strip().lower()

        if cmd in ("!çark", "!cark", "!çekiliş", "!cekilis"):
            if SADECE_YETKILILER and user.username.lower() not in YETKILILER:
                return await self.api.chat(f"⛔ @{user.username} çarkı sadece yetkililer çevirebilir!")

            if self.donuyor:
                return await self.api.chat("⏳🎡 Çark zaten dönüyor, bekle!")

            # Odadaki kişileri listeye al (bot hariç)
            adaylar = [isim for k, isim in self.oda.items() if "bot" not in k]

            if len(adaylar) < 2:
                return await self.api.chat("⚠️ Çark için odada en az 2 kişi olmalı!")

            self.donuyor = True
            try:
                try: await self.api.send_emote("dance-tiktok8")
                except Exception: pass
                await self.api.chat(f"🎡🔥 ÇARK DÖNMEYE BAŞLADI! ({len(adaylar)} Kişi) 🔥🎡")
                await asyncio.sleep(1.5)

                animasyonlar = [
                    f"🎰⚡💨 İbre hızla dönüyor... @{random.choice(adaylar)} ? 👀",
                    f"🎯✨💫 Yoksa @{random.choice(adaylar)} mı geliyor?! 🔥",
                    f"⏳💥🎲 Yavaşlıyor... @{random.choice(adaylar)} üzerinde mi duracak?! 😱"
                ]
                for mesaj in animasyonlar:
                    await self.api.chat(mesaj)
                    await asyncio.sleep(1.5)

                kazanan = random.choice(adaylar)
                try: await self.api.send_emote("emote-celebrate")
                except Exception: pass
                
                await self.api.chat("🎊🎉🥳🥁🥁🥁 VE KAZANAN... 🥁🥁🥁🥳🎉🎊")
                await asyncio.sleep(1)
                await self.api.chat(f"👑🏆✨ TEBRİKLER @{kazanan}! ÇARK SENDE DURDU! ✨🏆👑")

            finally:
                self.donuyor = False

if __name__ == "__main__":
    asyncio.run(BenimBotum().run(ODA_ID, API_TOKEN))
