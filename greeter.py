import json, os, random, threading, time, urllib.request
from datetime import datetime
from http.server import BaseHTTPRequestHandler, HTTPServer
from sukarisebot import Bot, Location, User

class PingHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"ASKODASIBOT 7/24 AKTIF!")
    def log_message(self, format, *args):
        pass

threading.Thread(target=lambda: HTTPServer(("0.0.0.0", int(os.environ.get("PORT", 10000))), PingHandler).serve_forever(), daemon=True).start()

OWNER = "alo911"
SOHBET_WEBHOOK = "https://discord.com"
RAPOR_WEBHOOK = "https://discord.com"

def dc_log(url, baslik, mesaj, renk=3447003):
    if not url: return
    veri = {"embeds": [{"title": baslik, "description": mesaj, "color": renk, "footer": {"text": f"AŞKODASI LOG • {datetime.now().strftime('%d.%m.%Y %H:%M')}"}}]}
    try: urllib.request.urlopen(urllib.request.Request(url, data=json.dumps(veri).encode(), headers={"Content-Type": "application/json", "User-Agent": "Mozilla/5.0"}), timeout=5)
    except Exception: pass

def yukle(dosya, varsayilan):
    return json.load(open(dosya, "r", encoding="utf-8")) if os.path.exists(dosya) else varsayilan

def kaydet(dosya, veri):
    json.dump(veri, open(dosya, "w", encoding="utf-8"), ensure_ascii=False, indent=2)

class BenimBotum(Bot):
    def __init__(self):
        super().__init__()
        self.roller = yukle("roller.json", {"staff": [], "mod": []})
        self.reportlar = yukle("reportlar.json", [])
        self.odadakiler = {}
        self.son_rep = {}

    def yetki(self, u):
        u = u.lower()
        return 3 if u == OWNER else (2 if u in self.roller["staff"] else (1 if u in self.roller["mod"] else 0))

    async def id_bul(self, isim):
        h = isim.lstrip("@").lower()
        if h in self.odadakiler: return self.odadakiler[h].id
        for u in getattr(getattr(self, "room", None), "users", []):
            if u.username.lower() == h: return u.id
        return None

    async def on_start(self, session_metadata):
        print("BOT 7/24 ODAYA BAGLANDI!")
        dc_log(SOHBET_WEBHOOK, "🟢 Bot Aktif (7/24)", "ASKODASIBOT bulut sunucusundan odaya bağlandı ve canlı kayıt başladı!", 3066993)

    async def on_user_join(self, user: User, position: Location):
        self.odadakiler[user.username.lower()] = user
        dc_log(SOHBET_WEBHOOK, "📥 Odaya Katıldı", f"**@{user.username}** odaya giriş yaptı.", 3066993)
        await self.api.chat(f"Hoş geldin @{user.username}! Komutlar için !help yaz.")

    async def on_user_leave(self, user: User):
        self.odadakiler.pop(user.username.lower(), None)
        dc_log(SOHBET_WEBHOOK, "📤 Odadan Ayrıldı", f"**@{user.username}** odadan çıktı.", 15158332)

    async def on_chat(self, user: User, message: str):
        dc_log(SOHBET_WEBHOOK, f"💬 @{user.username}", message, 3447003)
        self.odadakiler[user.username.lower()] = user
        msg = message.strip()
        if not msg.startswith("!"): return
        p = msg.split()
        cmd = p[0].lower()
        arg = p[1].lstrip("@") if len(p) > 1 else ""
        yv = self.yetki(user.username)

        if cmd == "!help":
            await self.api.chat("Komutlar: !report @isim sebep | !ls | !roll | !dans | Mod+: !reportlar, !kick, !mute | Staff+: !ban, !unban, !modekle | Owner: !staffekle")
        elif cmd == "!ls":
            s = ", ".join(f"@{x}" for x in self.roller["staff"]) or "Yok"
            m = ", ".join(f"@{x}" for x in self.roller["mod"]) or "Yok"
            await self.api.chat(f"Owner: @{OWNER} | STAFF: {s} | MOD: {m}")
        elif cmd == "!roll":
            await self.api.chat(f"@{user.username} zar attı: {random.randint(1, 6)}")
        elif cmd == "!dans":
            await self.api.send_emote("dance-macarena")
        elif cmd == "!report":
            simdi = time.time()
            g = user.username.lower()
            if simdi - self.son_rep.get(g, 0) < 20:
                return await self.api.chat(f"@{user.username}, tekrar report için {int(20 - (simdi - self.son_rep.get(g, 0)))} sn bekle.")
            if len(p) < 3: return await self.api.chat("Kullanım: !report @kullanici sebep")
            hedef, sebep = p[1].lstrip("@"), " ".join(p[2:])
            kayit = {"id": len(self.reportlar) + 1, "tarih": datetime.now().strftime("%d.%m.%Y %H:%M"), "eden": user.username, "edilen": hedef, "sebep": sebep}
            self.reportlar.append(kayit)
            kaydet("reportlar.json", self.reportlar)
            self.son_rep[g] = simdi
            dc_log(RAPOR_WEBHOOK, f"🚨 YENİ RAPOR (#{kayit['id']})", f"**Şikayet Eden:** @{user.username}\n**Şikayet Edilen:** @{hedef}\n**Sebep:** {sebep}", 15158332)
            await self.api.chat(f"@{user.username}, @{hedef} bildirimin kaydedildi (#{kayit['id']}).")
        elif cmd == "!reportlar" and yv >= 1:
            if not self.reportlar: return await self.api.chat("Henüz report yok.")
            for r in self.reportlar[-3:]: await self.api.chat(f"#{r['id']} [{r['tarih']}] @{r['eden']} -> @{r['edilen']}: {r['sebep']}")
        elif cmd == "!reporttemizle" and yv >= 3:
            self.reportlar = []
            kaydet("reportlar.json", self.reportlar)
            await self.api.chat("Reportlar temizlendi.")
        elif cmd == "!staffekle" and yv >= 3 and arg:
            if arg.lower() not in self.roller["staff"]: self.roller["staff"].append(arg.lower()); kaydet("roller.json", self.roller)
            await self.api.chat(f"@{arg} artık STAFF!")
        elif cmd == "!staffsil" and yv >= 3 and arg:
            if arg.lower() in self.roller["staff"]: self.roller["staff"].remove(arg.lower()); kaydet("roller.json", self.roller); await self.api.chat(f"@{arg} STAFF listesinden silindi.")
        elif cmd == "!modekle" and yv >= 2 and arg:
            if arg.lower() not in self.roller["mod"]: self.roller["mod"].append(arg.lower()); kaydet("roller.json", self.roller)
            await self.api.chat(f"@{arg} artık MOD!")
        elif cmd == "!modsil" and yv >= 2 and arg:
            if arg.lower() in self.roller["mod"]: self.roller["mod"].remove(arg.lower()); kaydet("roller.json", self.roller); await self.api.chat(f"@{arg} MOD listesinden silindi.")
        elif cmd in ("!kick", "!mute", "!ban") and arg:
            if (cmd in ("!kick", "!mute") and yv < 1) or (cmd == "!ban" and yv < 2): return await self.api.chat("Yetkin yok.")
            uid = await self.id_bul(arg)
            if not uid: return await self.api.chat(f"@{arg} odada bulunamadı.")
            try:
                await getattr(self.api, cmd[1:])(uid)
                await self.api.chat(f"@{arg} işlem başarılı ({cmd})!")
            except Exception as e: await self.api.chat(f"Hata: {e}")
        elif cmd == "!unban" and yv >= 2 and arg:
            try: await self.api.unban(arg); await self.api.chat(f"@{arg} yasağı kaldırıldı!")
            except Exception as e: await self.api.chat(f"Hata: {e}")

if __name__ == "__main__":
    BenimBotum().start()
