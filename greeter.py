import asyncio, json, os, random, threading, time, urllib.request
from datetime import datetime
from http.server import BaseHTTPRequestHandler, HTTPServer
from sukarisebot import Bot, Location, User

class PingHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200); self.end_headers(); self.wfile.write(b"ASKODASIBOT 7/24 AKTIF!")
    def log_message(self, format, *args): pass

threading.Thread(target=lambda: HTTPServer(("0.0.0.0", int(os.environ.get("PORT", 10000))), PingHandler).serve_forever(), daemon=True).start()

OWNER = "alo911"
VIP_SINIRI = 500000
WEBHOOK = "https://discord.com"

def dc_log(baslik, mesaj, renk=3447003):
    veri = {"embeds": [{"title": baslik, "description": mesaj, "color": renk, "footer": {"text": f"AŞKODASI LOG • {datetime.now().strftime('%d.%m.%Y %H:%M')}"}}]}
    try: urllib.request.urlopen(urllib.request.Request(WEBHOOK, data=json.dumps(veri).encode(), headers={"Content-Type": "application/json", "User-Agent": "Mozilla/5.0"}), timeout=5)
    except Exception: pass

def yukle(d, v): return json.load(open(d, "r", encoding="utf-8")) if os.path.exists(d) else v
def kaydet(d, v): json.dump(v, open(d, "w", encoding="utf-8"), ensure_ascii=False, indent=2)

class BenimBotum(Bot):
    def __init__(self):
        super().__init__()
        self.roller = yukle("roller.json", {"staff": [], "mod": [], "vip": []})
        self.roller.setdefault("vip", [])
        self.bagislar = yukle("bagislar.json", {})
        self.reportlar = yukle("reportlar.json", [])
        self.odadakiler, self.son_rep, self.son_duyuru = {}, {}, {}

    def yetki(self, u):
        u = u.lower()
        if u == OWNER: return 4
        if u in self.roller["staff"]: return 3
        if u in self.roller["mod"]: return 2
        if u in self.roller["vip"]: return 1
        return 0

    async def id_bul(self, isim):
        h = isim.lstrip("@").lower()
        if h in self.odadakiler: return self.odadakiler[h].id
        for u in getattr(getattr(self, "room", None), "users", []):
            if u.username.lower() == h: return u.id
        return None

    async def arka_plan_dongusu(self):
        danslar = ["dance-macarena", "dance-tiktok8", "dance-blackpink", "dance-tiktok2", "emote-wave"]
        duyurular = [
            "💘 Aşk Odası 🇹🇷🇷🇺 | Komutlar: !help | Aşk ölçer: !ask @isim | VIP (500K Gold): !duyuru, !vipdans",
            "💘 Комната Любви 🇹🇷🇷🇺 | Команды: !help | Совместимость: !ask @ник | VIP (500K Gold): !duyuru"
        ]
        sayac = 0
        while True:
            await asyncio.sleep(12)
            sayac += 1
            try: await self.api.send_emote(random.choice(danslar))
            except Exception: pass
            if sayac % 50 == 0:
                try: await self.api.chat(random.choice(duyurular))
                except Exception: pass

    async def on_start(self, session_metadata):
        print("BOT 7/24 ODAYA BAGLANDI!")
        dc_log("🟢 Bot Aktif (7/24)", "ASKODASIBOT yeni özellikleriyle odaya bağlandı!", 3066993)
        asyncio.create_task(self.arka_plan_dongusu())

    async def on_user_join(self, user: User, position: Location):
        u = user.username
        self.odadakiler[u.lower()] = user
        yv = self.yetki(u)
        dc_log("📥 Katıldı", f"**@{u}** odaya girdi.", 3066993)
        if yv == 4:
            await self.api.chat(f"👑✨ MEKANIN SAHİBİ @{u} ODAYA TEŞRİF ETTİ! HOŞ GELDİN KRAL! ✨👑")
        elif yv in (2, 3):
            await self.api.chat(f"🛡️🔥 YETKİLİMİZ @{u} ODAYA GİRİŞ YAPTI! HOŞ GELDİN! 🔥🛡️")
        elif yv == 1:
            await self.api.chat(f"💎✨ DİKKAT! VIP ÜYEMİZ @{u} SAHNEDE! HOŞ GELDİN! ✨💎")
        else:
            await self.api.chat(f"🌹✨ Hoş geldin @{u}! / Добро пожаловать! 🇹🇷🇷🇺 Eğlence ve komutlar için !help yaz! ✨🌹")

    async def on_user_leave(self, user: User):
        self.odadakiler.pop(user.username.lower(), None)
        dc_log("📤 Ayrıldı", f"**@{user.username}** odadan çıktı.", 15158332)

    async def on_tip(self, sender: User, receiver: User, tip) -> None:
        miktar = getattr(tip, "amount", 0)
        u = sender.username.lower()
        toplam = self.bagislar.get(u, 0) + miktar
        self.bagislar[u] = toplam
        kaydet("bagislar.json", self.bagislar)
        dc_log("💰 Bahşiş (Tip)", f"**@{sender.username}** -> **{miktar} Gold** (Toplam: {toplam})", 15844367)
        await self.api.chat(f"💖🎉 TEŞEKKÜRLER @{sender.username}! {miktar} Gold bahşiş için çok sağ ol! 🎉💖")
        if toplam >= VIP_SINIRI and u not in self.roller["vip"]:
            self.roller["vip"].append(u)
            kaydet("roller.json", self.roller)
            await self.api.chat(f"💎👑 TEBRİKLER @{sender.username}! 500.000 Gold sınırını geçtin ve ARTIK VIP OLDUN! (!help yaz) 👑💎")

    async def on_chat(self, user: User, message: str):
        dc_log(f"💬 @{user.username}", message, 3447003)
        self.odadakiler[user.username.lower()] = user
        msg = message.strip()
        if not msg.startswith("!"): return
        p = msg.split()
        cmd = p[0].lower()
        arg = p[1].lstrip("@") if len(p) > 1 else ""
        yv = self.yetki(user.username)

        if cmd == "!help":
            await self.api.chat("📜 Komutlar: !ask @isim | !report @isim sebep | !ls | !roll | 💎 VIP: !duyuru mesaj, !vipdans | 👮 Mod+: !kick, !mute, !reportlar | 🛡️ Staff+: !ban, !unban, !modekle | 👑 Owner: !staffekle, !vipekle")
        elif cmd == "!ls":
            s = ", ".join(f"@{x}" for x in self.roller["staff"]) or "Yok"
            m = ", ".join(f"@{x}" for x in self.roller["mod"]) or "Yok"
            v = ", ".join(f"@{x}" for x in self.roller["vip"]) or "Yok"
            await self.api.chat(f"👑 Owner: @{OWNER} | 🛡️ STAFF: {s} | 👮 MOD: {m} | 💎 VIP: {v}")
        elif cmd == "!ask":
            if not arg: return await self.api.chat("💘 Kullanım: !ask @kullanici")
            oran = random.randint(1, 100)
            yorum = "💍 Evlilik yolu göründü!" if oran > 80 else ("🔥 Harika bir uyum!" if oran > 50 else "💔 Arkadaş kalsanız daha iyi...")
            await self.api.chat(f"💘 @{user.username} ❤️ @{arg} Aşk Uyumu: %{oran} — {yorum}")
        elif cmd == "!roll":
            await self.api.chat(f"🎲 @{user.username} zar attı: {random.randint(1, 6)}")
        elif cmd == "!duyuru":
            if yv < 1: return await self.api.chat("💎 Bu komut sadece VIP ve yetkililere özeldir! (500K Gold tip atarak VIP olabilirsin)")
            if len(p) < 2: return await self.api.chat("Kullanım: !duyuru mesajınız")
            simdi = time.time()
            if simdi - self.son_duyuru.get(user.username.lower(), 0) < 30: return await self.api.chat("⏳ Yeni duyuru için 30 sn bekle.")
            self.son_duyuru[user.username.lower()] = simdi
            await self.api.chat(f"📢💎 [VIP DUYURU - @{user.username}]: {' '.join(p[1:])} 💎📢")
        elif cmd == "!vipdans":
            if yv < 1: return await self.api.chat("💎 Bu komut sadece VIP ve yetkililere özeldir!")
            await self.api.send_emote("dance-tiktok8")
            await self.api.chat(f"💃✨ VIP Üyemiz @{user.username} için özel şov başladı! ✨💃")
        elif cmd == "!report":
            simdi = time.time()
            g = user.username.lower()
            if simdi - self.son_rep.get(g, 0) < 20: return await self.api.chat(f"⏳ Tekrar report için {int(20 - (simdi - self.son_rep.get(g, 0)))} sn bekle.")
            if len(p) < 3: return await self.api.chat("Kullanım: !report @kullanici sebep")
            hedef, sebep = p[1].lstrip("@"), " ".join(p[2:])
            kayit = {"id": len(self.reportlar) + 1, "tarih": datetime.now().strftime("%d.%m.%Y %H:%M"), "eden": user.username, "edilen": hedef, "sebep": sebep}
            self.reportlar.append(kayit); kaydet("reportlar.json", self.reportlar); self.son_rep[g] = simdi
            dc_log(f"🚨 YENİ RAPOR (#{kayit['id']})", f"**Eden:** @{user.username}\n**Edilen:** @{hedef}\n**Sebep:** {sebep}", 15158332)
            await self.api.chat(f"✅ @{user.username}, @{hedef} bildirimin kaydedildi (#{kayit['id']}).")
        elif cmd == "!reportlar" and yv >= 2:
            if not self.reportlar: return await self.api.chat("Henüz report yok.")
            for r in self.reportlar[-3:]: await self.api.chat(f"#{r['id']} [{r['tarih']}] @{r['eden']} -> @{r['edilen']}: {r['sebep']}")
        elif cmd == "!reporttemizle" and yv >= 4:
            self.reportlar = []; kaydet("reportlar.json", self.reportlar); await self.api.chat("🗑️ Reportlar temizlendi.")
        elif cmd == "!vipekle" and yv >= 3 and arg:
            if arg.lower() not in self.roller["vip"]: self.roller["vip"].append(arg.lower()); kaydet("roller.json", self.roller)
            await self.api.chat(f"💎 @{arg} artık VIP üye!")
        elif cmd == "!vipsil" and yv >= 3 and arg:
            if arg.lower() in self.roller["vip"]: self.roller["vip"].remove(arg.lower()); kaydet("roller.json", self.roller); await self.api.chat(f"🗑️ @{arg} VIP listesinden çıkarıldı.")
        elif cmd == "!staffekle" and yv >= 4 and arg:
            if arg.lower() not in self.roller["staff"]: self.roller["staff"].append(arg.lower()); kaydet("roller.json", self.roller)
            await self.api.chat(f"🛡️ @{arg} artık STAFF!")
        elif cmd == "!staffsil" and yv >= 4 and arg:
            if arg.lower() in self.roller["staff"]: self.roller["staff"].remove(arg.lower()); kaydet("roller.json", self.roller); await self.api.chat(f"🗑️ @{arg} STAFF listesinden silindi.")
        elif cmd == "!modekle" and yv >= 3 and arg:
            if arg.lower() not in self.roller["mod"]: self.roller["mod"].append(arg.lower()); kaydet("roller.json", self.roller)
            await self.api.chat(f"👮 @{arg} artık MOD!")
        elif cmd == "!modsil" and yv >= 3 and arg:
