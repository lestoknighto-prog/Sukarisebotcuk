import asyncio, json, os, random, threading, time, urllib.request
from datetime import datetime
from http.server import BaseHTTPRequestHandler, HTTPServer
from sukarisebot import Bot, Location, User

class Ping(BaseHTTPRequestHandler):
    def do_GET(self): self.send_response(200); self.end_headers(); self.wfile.write(b"OK")
    def log_message(self, *a): pass

threading.Thread(target=lambda: HTTPServer(("0.0.0.0", int(os.environ.get("PORT", 10000))), Ping).serve_forever(), daemon=True).start()

OWNER, VIP_SINIR = "alo911", 500000
WEBHOOK = "https://discord.com"

def dc(b, m, r=3447003):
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
        self.bagis, self.rep = yukle("bagislar.json", {}), yukle("reportlar.json", [])
        self.oda, self.konum, self.srep, self.sduy = {}, {}, {}, {}

    def yetki(self, u):
        u = u.lower()
        return 4 if u == OWNER else (3 if u in self.roller["staff"] else (2 if u in self.roller["mod"] else (1 if u in self.roller["vip"] else 0)))

    async def id_bul(self, isim):
        h = isim.lstrip("@").lower()
        if h in self.oda: return self.oda[h].id
        for u in getattr(getattr(self, "room", None), "users", []):
            if u.username.lower() == h: return u.id
        return None

    async def dongu(self):
        dans = ["dance-macarena", "dance-tiktok8", "dance-blackpink", "dance-tiktok2", "emote-wave"]
        s = 0
        while True:
            await asyncio.sleep(12); s += 1
            try: await self.api.send_emote(random.choice(dans))
            except Exception: pass
            if s % 50 == 0:
                try: await self.api.chat("💘 Aşk Odası 🇹🇷🇷🇺 | !help | !ask @isim | VIP (500K Gold): !mute (max 15dk), !git, !duyuru, !vipdans")
                except Exception: pass

    async def on_start(self, sm):
        dc("🟢 Bot Aktif (7/24)", "ASKODASIBOT güncellenmiş ışınlanma ve mute/unmute ile bağlandı!", 3066993)
        asyncio.create_task(self.dongu())

    async def on_user_join(self, user: User, pos: Location):
        u = user.username; self.oda[u.lower()], self.konum[u.lower()], yv = user, pos, self.yetki(u)
        dc("📥 Katıldı", f"**@{u}** odaya girdi.", 3066993)
        if yv == 4: await self.api.chat(f"👑✨ MEKANIN SAHİBİ @{u} ODAYA TEŞRİF ETTİ! HOŞ GELDİN KRAL! ✨👑")
        elif yv in (2, 3): await self.api.chat(f"🛡️🔥 YETKİLİMİZ @{u} ODAYA GİRİŞ YAPTI! HOŞ GELDİN! 🔥🛡️")
        elif yv == 1: await self.api.chat(f"💎✨ DİKKAT! VIP ÜYEMİZ @{u} SAHNEDE! HOŞ GELDİN! ✨💎")
        else: await self.api.chat(f"🌹✨ Hoş geldin @{u}! / Добро пожаловать! 🇹🇷🇷🇺 Komutlar için !help yaz! ✨🌹")

    async def on_user_move(self, user: User, pos: Location):
        self.oda[user.username.lower()], self.konum[user.username.lower()] = user, pos

    async def on_user_leave(self, user: User):
        self.oda.pop(user.username.lower(), None); self.konum.pop(user.username.lower(), None)
        dc("📤 Ayrıldı", f"**@{user.username}** odadan çıktı.", 15158332)

    async def on_tip(self, s: User, r: User, tip):
        m, u = getattr(tip, "amount", 0), s.username.lower()
        t = self.bagis.get(u, 0) + m; self.bagis[u] = t; kaydet("bagislar.json", self.bagis)
        dc("💰 Bahşiş", f"**@{s.username}** -> **{m} Gold** (Toplam: {t})", 15844367)
        await self.api.chat(f"💖🎉 TEŞEKKÜRLER @{s.username}! {m} Gold bahşiş için sağ ol! 🎉💖")
        if t >= VIP_SINIR and u not in self.roller["vip"]:
            self.roller["vip"].append(u); kaydet("roller.json", self.roller)
            await self.api.chat(f"💎👑 TEBRİKLER @{s.username}! 500K Gold sınırını geçtin ve ARTIK VIP OLDUN! 👑💎")

    async def on_chat(self, user: User, message: str):
        dc(f"💬 @{user.username}", message, 3447003); self.oda[user.username.lower()] = user
        if not message.strip().startswith("!"): return
        p = message.strip().split(); cmd = p[0].lower(); arg = p[1].lstrip("@") if len(p) > 1 else ""; yv = self.yetki(user.username)
        if cmd == "!help": await self.api.chat("📜 !ask @isim | !report @isim sebep (5 rep=Oto Mute) | !ls | !roll | 💎 VIP: !mute (max 15dk), !git, !duyuru, !vipdans | 👮 Mod+: !tp, !gel, !kick, !unmute, !reportlar | 🛡️ Staff+: !ban, !unban, !modekle/sil, !vipekle/sil | 👑 Owner: !staffekle/sil")
        elif cmd == "!ls":
            s, m, v = ", ".join(f"@{x}" for x in self.roller["staff"]) or "Yok", ", ".join(f"@{x}" for x in self.roller["mod"]) or "Yok", ", ".join(f"@{x}" for x in self.roller["vip"]) or "Yok"
            await self.api.chat(f"👑 Owner: @{OWNER} | 🛡️ STAFF: {s} | 👮 MOD: {m} | 💎 VIP: {v}")
        elif cmd == "!ask" and arg:
            o = random.randint(1, 100); await self.api.chat(f"💘 @{user.username} ❤️ @{arg} Aşk Uyumu: %{o} — {'💍 Evlilik!' if o > 80 else ('🔥 Harika!' if o > 50 else '💔 Arkadaş...')}")
        elif cmd == "!roll": await self.api.chat(f"🎲 @{user.username} zar attı: {random.randint(1, 6)}")
        elif cmd in ("!tp", "!gel") and yv >= 2 and arg:
            uid = await self.id_bul(arg)
            pos = self.konum.get(user.username.lower()) or next((u.position for u in getattr(getattr(self, "room", None), "users", []) if u.username.lower() == user.username.lower()), None)
            if not uid or not pos: return await self.api.chat("❌ Kullanıcı bulunamadı veya önce bir adım yürü.")
            try: await self.api.teleport(uid, pos); await self.api.chat(f"⚡ @{arg} yanına çekildi!")
            except Exception as e: await self.api.chat(f"⚠️ TP Hatası: {e}")
        elif cmd == "!git" and yv >= 1 and arg:
            pos = self.konum.get(arg.lower()) or next((u.position for u in getattr(getattr(self, "room", None), "users", []) if u.username.lower() == arg.lower()), None)
            if not pos: return await self.api.chat(f"❌ @{arg} odada bulunamadı.")
            try: await self.api.teleport(user.id, pos); await self.api.chat(f"⚡ @{user.username}, @{arg} yanına gitti!")
            except Exception as e: await self.api.chat(f"⚠️ Git Hatası: {e}")
        elif cmd == "!duyuru" and yv >= 1 and len(p) > 1 and time.time() - self.sduy.get(user.username.lower(), 0) >= 30:
            self.sduy[user.username.lower()] = time.time(); await self.api.chat(f"📢💎 [VIP - @{user.username}]: {' '.join(p[1:])} 💎📢")
        elif cmd == "!vipdans" and yv >= 1:
            await self.api.send_emote("dance-tiktok8"); await self.api.chat(f"💃✨ VIP @{user.username} şovu başladı! ✨💃")
        elif cmd == "!report" and len(p) >= 3:
            g = user.username.lower()
            if time.time() - self.srep.get(g, 0) < 20: return await self.api.chat("⏳ 20 sn bekle.")
            hedef, sebep = p[1].lstrip("@"), " ".join(p[2:])
            k = {"id": len(self.rep) + 1, "tarih": datetime.now().strftime("%d.%m.%Y %H:%M"), "eden": user.username, "edilen": hedef, "sebep": sebep}
            self.rep.append(k); kaydet("reportlar.json", self.rep); self.srep[g] = time.time()
            rs = sum(1 for r in self.rep if r["edilen"].lower() == hedef.lower())
            dc(f"🚨 RAPOR (#{k['id']})", f"**Eden:** @{user.username}\n**Edilen:** @{hedef} ({rs}/5)\n**Sebep:** {sebep}", 15158332)
            await self.api.chat(f"✅ @{hedef} bildirildi ({rs}/5).")
            if rs >= 5 and (uid := await self.id_bul(hedef)):
                try: await self.api.mute(uid, 900); dc("🔇 OTO-MUTE", f"**@{hedef}** 5 rapordan 15 dk susturuldu!", 15158332); await self.api.chat(f"🔇🚨 @{hedef} 5 rapordan 15 DK SUSTURULDU!")
                except Exception as e: await self.api.chat(f"⚠️ Oto-mute hatası: {e}")
        elif cmd == "!reportlar" and yv >= 2:
            for r in self.rep[-3:]: await self.api.chat(f"#{r['id']} @{r['eden']} -> @{r['edilen']}: {r['sebep']}")
        elif cmd == "!reporttemizle" and yv >= 4: self.rep = []; kaydet("reportlar.json", self.rep); await self.api.chat("🗑️ Reportlar temizlendi.")
        elif cmd in ("!vipekle", "!vipsil", "!staffekle", "!staffsil", "!modekle", "!modsil") and arg:
            rol = "vip" if "vip" in cmd else ("staff" if "staff" in cmd else "mod")
            if (rol == "staff" and yv < 4) or (rol in ("vip", "mod") and yv < 3): return
            if "ekle" in cmd and arg.lower() not in self.roller[rol]: self.roller[rol].append(arg.lower()); kaydet("roller.json", self.roller); await self.api.chat(f"✅ @{arg} artık {rol.upper()}!")
            elif "sil" in cmd and arg.lower() in self.roller[rol]: self.roller[rol].remove(arg.lower()); kaydet("roller.json", self.roller); await self.api.chat(f"🗑️ @{arg} {rol.upper()}'dan silindi.")
        elif cmd == "!mute" and arg and yv >= 1:
            if not (uid := await self.id_bul(arg)): return await self.api.chat(f"❌ @{arg} odada bulunamadı.")
            dk = int(p[2]) if len(p) > 2 and p[2].isdigit() else 15
            if yv == 1 and dk > 15: return await self.api.chat("💎 VIP max 15 dk susturabilir!")
            try: await self.api.mute(uid, dk * 60); await self.api.chat(f"🔇 @{arg} {dk} dk susturuldu!")
            except Exception as e: await self.api.chat(f"⚠️ Mute Hatası: {e}")
        elif cmd == "!unmute" and yv >= 2 and arg:
            if not (uid := await self.id_bul(arg)): return await self.api.chat(f"❌ @{arg} odada bulunamadı.")
