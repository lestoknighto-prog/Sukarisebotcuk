import asyncio, json, os, random, threading, time, urllib.request
from datetime import datetime
from http.server import BaseHTTPRequestHandler, HTTPServer
from sukarisebot import Bot, Location, User

class PingHandler(BaseHTTPRequestHandler):
    def do_GET(self): self.send_response(200); self.end_headers(); self.wfile.write(b"OK")
    def log_message(self, *a): pass

threading.Thread(target=lambda: HTTPServer(("0.0.0.0", int(os.environ.get("PORT", 10000))), PingHandler).serve_forever(), daemon=True).start()

OWNER, VIP_SINIRI = "alo911", 500000
WEBHOOK = "https://discord.com"

def dc_log(b, m, r=3447003):
    v = {"embeds": [{"title": b, "description": m, "color": r, "footer": {"text": datetime.now().strftime("%d.%m.%Y %H:%M")}}]}
    try: urllib.request.urlopen(urllib.request.Request(WEBHOOK, data=json.dumps(v).encode(), headers={"Content-Type": "application/json", "User-Agent": "Mozilla/5.0"}), timeout=5)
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
        self.odadakiler, self.konumlar, self.son_rep, self.son_duyuru = {}, {}, {}, {}

    def yetki(self, u):
        u = u.lower()
        return 4 if u == OWNER else (3 if u in self.roller["staff"] else (2 if u in self.roller["mod"] else (1 if u in self.roller["vip"] else 0)))

    async def id_bul(self, isim):
        h = isim.lstrip("@").lower()
        if h in self.odadakiler: return self.odadakiler[h].id
        for u in getattr(getattr(self, "room", None), "users", []):
            if u.username.lower() == h: return u.id
        return None

    async def dongu(self):
        danslar = ["dance-macarena", "dance-tiktok8", "dance-blackpink", "dance-tiktok2", "emote-wave"]
        s = 0
        while True:
            await asyncio.sleep(12); s += 1
            try: await self.api.send_emote(random.choice(danslar))
            except Exception: pass
            if s % 50 == 0:
                try: await self.api.chat("💘 Aşk Odası 🇹🇷🇷🇺 | !help | !ask @isim | VIP (500K Gold): !mute (max 15dk), !git, !duyuru, !vipdans")
                except Exception: pass

    async def on_start(self, session_metadata):
        dc_log("🟢 Bot Aktif (7/24)", "ASKODASIBOT yeni kurallarla bağlandı!", 3066993)
        asyncio.create_task(self.dongu())

    async def on_user_join(self, user: User, position: Location):
        u = user.username; self.odadakiler[u.lower()] = user; self.konumlar[u.lower()] = position; yv = self.yetki(u)
        dc_log("📥 Katıldı", f"**@{u}** odaya girdi.", 3066993)
        if yv == 4: await self.api.chat(f"👑✨ MEKANIN SAHİBİ @{u} ODAYA TEŞRİF ETTİ! HOŞ GELDİN KRAL! ✨👑")
        elif yv in (2, 3): await self.api.chat(f"🛡️🔥 YETKİLİMİZ @{u} ODAYA GİRİŞ YAPTI! HOŞ GELDİN! 🔥🛡️")
        elif yv == 1: await self.api.chat(f"💎✨ DİKKAT! VIP ÜYEMİZ @{u} SAHNEDE! HOŞ GELDİN! ✨💎")
        else: await self.api.chat(f"🌹✨ Hoş geldin @{u}! / Добро пожаловать! 🇹🇷🇷🇺 Komutlar için !help yaz! ✨🌹")

    async def on_user_move(self, user: User, destination: Location):
        self.odadakiler[user.username.lower()] = user; self.konumlar[user.username.lower()] = destination

    async def on_user_leave(self, user: User):
        self.odadakiler.pop(user.username.lower(), None); self.konumlar.pop(user.username.lower(), None)
        dc_log("📤 Ayrıldı", f"**@{user.username}** odadan çıktı.", 15158332)

    async def on_tip(self, sender: User, receiver: User, tip) -> None:
        m = getattr(tip, "amount", 0); u = sender.username.lower()
        t = self.bagislar.get(u, 0) + m; self.bagislar[u] = t; kaydet("bagislar.json", self.bagislar)
        dc_log("💰 Bahşiş", f"**@{sender.username}** -> **{m} Gold** (Toplam: {t})", 15844367)
        await self.api.chat(f"💖🎉 TEŞEKKÜRLER @{sender.username}! {m} Gold bahşiş için sağ ol! 🎉💖")
        if t >= VIP_SINIRI and u not in self.roller["vip"]:
            self.roller["vip"].append(u); kaydet("roller.json", self.roller)
            await self.api.chat(f"💎👑 TEBRİKLER @{sender.username}! 500K Gold sınırını geçtin ve ARTIK VIP OLDUN! 👑💎")

    async def on_chat(self, user: User, message: str):
        dc_log(f"💬 @{user.username}", message, 3447003)
        self.odadakiler[user.username.lower()] = user
        if not message.strip().startswith("!"): return
        p = message.strip().split(); cmd = p[0].lower(); arg = p[1].lstrip("@") if len(p) > 1 else ""; yv = self.yetki(user.username)

        if cmd == "!help": await self.api.chat("📜 !ask @isim | !report @isim sebep (5 rep=Oto Mute) | !ls | !roll | 💎 VIP: !mute @isim (max 15dk), !git, !duyuru, !vipdans | 👮 Mod+: !tp, !gel, !kick, !unmute, !reportlar | 🛡️ Staff+: !ban, !unban, !modekle/sil, !vipekle/sil | 👑 Owner: !staffekle/sil")
        elif cmd == "!ls":
            s, m, v = ", ".join(f"@{x}" for x in self.roller["staff"]) or "Yok", ", ".join(f"@{x}" for x in self.roller["mod"]) or "Yok", ", ".join(f"@{x}" for x in self.roller["vip"]) or "Yok"
            await self.api.chat(f"👑 Owner: @{OWNER} | 🛡️ STAFF: {s} | 👮 MOD: {m} | 💎 VIP: {v}")
        elif cmd == "!ask":
            if not arg: return await self.api.chat("💘 Kullanım: !ask @kullanici")
            o = random.randint(1, 100)
            await self.api.chat(f"💘 @{user.username} ❤️ @{arg} Aşk Uyumu: %{o} — {'💍 Evlilik yolu göründü!' if o > 80 else ('🔥 Harika uyum!' if o > 50 else '💔 Arkadaş kalın...')}")
        elif cmd == "!roll": await self.api.chat(f"🎲 @{user.username} zar attı: {random.randint(1, 6)}")
        elif cmd in ("!tp", "!gel"):
            if yv < 2: return await self.api.chat("❌ Sadece MOD, STAFF ve OWNER kullanabilir.")
            if not arg: return await self.api.chat(f"Kullanım: {cmd} @kullanici")
            uid = await self.id_bul(arg); hedef_pos = self.konumlar.get(user.username.lower())
            if not uid or not hedef_pos: return await self.api.chat("❌ Kullanıcı bulunamadı veya önce bir adım yürümelisin.")
            try: await self.api.teleport(uid, hedef_pos); await self.api.chat(f"⚡ @{arg} yanına çekildi!")
            except Exception as e: await self.api.chat(f"⚠️ Hata: {e}")
        elif cmd == "!git":
            if yv < 1: return await self.api.chat("💎 Sadece VIP ve yetkililer kullanabilir.")
            if not arg: return await self.api.chat("Kullanım: !git @kullanici")
            hedef_pos = self.konumlar.get(arg.lower())
            if not hedef_pos: return await self.api.chat(f"❌ @{arg} odada bulunamadı veya henüz hareket etmedi.")
            try: await self.api.teleport(user.id, hedef_pos); await self.api.chat(f"⚡ @{user.username}, @{arg} yanına ışınlandı!")
            except Exception as e: await self.api.chat(f"⚠️ Hata: {e}")
        elif cmd == "!duyuru":
            if yv < 1: return await self.api.chat("💎 Sadece VIP ve yetkililer kullanabilir!")
            if len(p) < 2 or time.time() - self.son_duyuru.get(user.username.lower(), 0) < 30: return await self.api.chat("⏳ Kullanım: !duyuru mesaj (30 sn bekleme)")
            self.son_duyuru[user.username.lower()] = time.time()
            await self.api.chat(f"📢💎 [VIP DUYURU - @{user.username}]: {' '.join(p[1:])} 💎📢")
        elif cmd == "!vipdans":
            if yv < 1: return await self.api.chat("💎 Sadece VIP ve yetkililer kullanabilir!")
            await self.api.send_emote("dance-tiktok8"); await self.api.chat(f"💃✨ VIP @{user.username} için özel şov başladı! ✨💃")
        elif cmd == "!report":
            g = user.username.lower()
            if time.time() - self.son_rep.get(g, 0) < 20: return await self.api.chat(f"⏳ {int(20 - (time.time() - self.son_rep.get(g, 0)))} sn bekle.")
            if len(p) < 3: return await self.api.chat("Kullanım: !report @kullanici sebep")
            hedef, sebep = p[1].lstrip("@"), " ".join(p[2:])
            k = {"id": len(self.reportlar) + 1, "tarih": datetime.now().strftime("%d.%m.%Y %H:%M"), "eden": user.username, "edilen": hedef, "sebep": sebep}
            self.reportlar.append(k); kaydet("reportlar.json", self.reportlar); self.son_rep[g] = time.time()
            rep_sayisi = sum(1 for r in self.reportlar if r["edilen"].lower() == hedef.lower())
            dc_log(f"🚨 RAPOR (#{k['id']})", f"**Eden:** @{user.username}\n**Edilen:** @{hedef} ({rep_sayisi}/5)\n**Sebep:** {sebep}", 15158332)
            await self.api.chat(f"✅ @{user.username}, @{hedef} bildirimin kaydedildi ({rep_sayisi}/5).")
            if rep_sayisi >= 5:
                uid = await self.id_bul(hedef)
                if uid:
                    try:
                        await self.api.mute(uid, 900)
                        dc_log("🔇 OTO-MUTE", f"**@{hedef}** 5 rapora ulaştığı için 15 dk susturuldu!", 15158332)
                        await self.api.chat(f"🔇🚨 @{hedef} 5 rapora ulaştığı için sistem tarafından 15 DK OTOMATİK SUSTURULDU!")
                    except Exception as e: await self.api.chat(f"⚠️ Oto-mute hatası: {e}")
        elif cmd == "!reportlar" and yv >= 2:
            if not self.reportlar: return await self.api.chat("Henüz report yok.")
            for r in self.reportlar[-3:]: await self.api.chat(f"#{r['id']} [{r['tarih']}] @{r['eden']} -> @{r['edilen']}: {r['sebep']}")
        elif cmd == "!reporttemizle" and yv >= 4: self.reportlar = []; kaydet("reportlar.json", self.reportlar); await self.api.chat("🗑️ Reportlar temizlendi.")
        elif cmd == "!vipekle" and yv >= 3 and arg:
            if arg.lower() not in self.roller["vip"]: self.roller["vip"].append(arg.lower()); kaydet("roller.json", self.roller)
            await self.api.chat(f"💎 @{arg} artık VIP!")
