import asyncio
import json
import os
import random
import threading
import time
import urllib.request
from datetime import datetime
from http.server import BaseHTTPRequestHandler, HTTPServer
from sukarisebot import Bot, Location, User

OWNER = "alo911"
VIP_SINIR = 500000
SABIT_STAFF = []
WEBHOOK = "https://discord.com"

class Ping(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"OK")
    def log_message(self, *a):
        pass

threading.Thread(target=lambda: HTTPServer(("0.0.0.0", int(os.environ.get("PORT", 10000))), Ping).serve_forever(), daemon=True).start()

def dc(b, m, r=3447003):
    if not WEBHOOK.startswith("https://discord.com"):
        return
    v = {"embeds": [{"title": b, "description": m, "color": r, "footer": {"text": datetime.now().strftime("%d.%m.%Y %H:%M")}}]}
    try:
        req = urllib.request.Request(WEBHOOK, data=json.dumps(v).encode(), headers={"Content-Type": "application/json", "User-Agent": "Mozilla/5.0"})
        urllib.request.urlopen(req, timeout=5)
    except Exception:
        pass

def yukle(d, v):
    return json.load(open(d, "r", encoding="utf-8")) if os.path.exists(d) else v

def kaydet(d, v):
    json.dump(v, open(d, "w", encoding="utf-8"), ensure_ascii=False, indent=2)

class BenimBotum(Bot):
    def __init__(self):
        super().__init__()
        self.roller = yukle("roller.json", {"staff": list(SABIT_STAFF), "mod": [], "vip": []})
        for s in SABIT_STAFF:
            if s.lower() not in self.roller["staff"]:
                self.roller["staff"].append(s.lower())
        self.bagis = yukle("bagislar.json", {})
        self.rep = yukle("reportlar.json", [])
        self.banlar = yukle("banlar.json", {})
        ham_noktalar = yukle("noktalar.json", [])
        self.noktalar = [Location(n["x"], n["y"], n["z"]) for n in ham_noktalar]
        self.oda = {}
        self.srep = {}
        self.konumlar = {}

    def yetki(self, u):
        u = u.lower()
        if u == OWNER.lower(): return 4
        if u in self.roller["staff"]: return 3
        if u in self.roller["mod"]: return 2
        if u in self.roller["vip"]: return 1
        return 0

    async def id_bul(self, isim):
        h = isim.lstrip("@").lower()
        if h in self.oda:
            return self.oda[h].id
        for u in getattr(getattr(self, "room", None), "users", []):
            if u.username.lower() == h:
                return u.id
        return None

    async def yurut(self, hedef: Location):
        for metod in ("walk_to", "walk", "move", "set_position"):
            if hasattr(self.api, metod):
                try:
                    await getattr(self.api, metod)(hedef)
                    return True
                except Exception:
                    continue
        return False

    async def dongu(self):
        danslar = ["dance-macarena", "dance-tiktok8", "dance-blackpink", "dance-tiktok2", "emote-wave"]
        adim = 0
        while True:
            await asyncio.sleep(8)
            adim += 1
            try:
                if adim % 2 == 0:
                    hedef = random.choice(self.noktalar) if self.noktalar else Location(round(random.uniform(3.0, 10.0), 1), 0.0, round(random.uniform(3.0, 10.0), 1))
                    await self.yurut(hedef)
                else:
                    await self.api.send_emote(random.choice(danslar))
            except Exception:
                pass

    async def on_start(self, sm):
        dc("🟢 Bot Aktif (7/24)", "ASKODASIBOT aktif!", 3066993)
        asyncio.create_task(self.dongu())

    async def on_user_move(self, user: User, pos: Location):
        self.konumlar[user.username.lower()] = pos

    async def on_user_join(self, user: User, pos: Location):
        u = user.username
        self.oda[u.lower()] = user
        self.konumlar[u.lower()] = pos
        yv = self.yetki(u)
        dc("📥 Katıldı", f"**@{u}** girdi.", 3066993)
        if yv == 4:
            await self.api.chat(f"👑✨ MEKANIN SAHİBİ @{u} ODAYA TEŞRİF ETTİ! HOŞ GELDİN KRAL! ✨👑")
        elif yv in (2, 3):
            await self.api.chat(f"🛡️🔥 YETKİLİMİZ @{u} ODAYA GİRİŞ YAPTI! HOŞ GELDİN! 🔥🛡️")
        elif yv == 1:
            await self.api.chat(f"💎✨ DİKKAT! VIP ÜYEMİZ @{u} SAHNEDE! HOŞ GELDİN! ✨💎")
        else:
            await self.api.chat(f"🌹✨ Hoş geldin @{u}! / Добро пожаловать! 🇹🇷🇷🇺 Komutlar için !help yaz! ✨🌹")

    async def on_user_leave(self, user: User):
        self.oda.pop(user.username.lower(), None)
        self.konumlar.pop(user.username.lower(), None)
        dc("📤 Ayrıldı", f"**@{user.username}** çıktı.", 15158332)
        await self.api.chat(f"👋✨ Görüşürüz @{user.username}, yine bekleriz! / До встречи! ✨👋")

    async def on_tip(self, s: User, r: User, tip):
        m = getattr(tip, "amount", 0)
        u = s.username.lower()
        t = self.bagis.get(u, 0) + m
        self.bagis[u] = t
        kaydet("bagislar.json", self.bagis)
        dc("💰 Bahşiş", f"**@{s.username}** -> **{m} Gold**", 15844367)
        await self.api.chat(f"💖🎉 TEŞEKKÜRLER @{s.username}! {m} Gold için sağ ol! 🎉💖")
        if t >= VIP_SINIR and u not in self.roller["vip"]:
            self.roller["vip"].append(u)
            kaydet("roller.json", self.roller)
            await self.api.chat(f"💎👑 TEBRİKLER @{s.username}! 500K Gold ile ARTIK VIP OLDUN! 👑💎")

    async def on_chat(self, user: User, message: str):
        dc(f"💬 @{user.username}", message, 3447003)
        self.oda[user.username.lower()] = user
        if not message.strip().startswith("!"):
            return

        p = message.strip().split()
        cmd = p[0].lower()
        arg = p[1].lstrip("@") if len(p) > 1 else ""
        yv = self.yetki(user.username)

        if cmd == "!help":
            await self.api.chat("📜 !report @isim sebep | !ls | 💎 VIP: !mute | 👮 Mod+: !kick, !unmute, !reportlar | 🛡️ Staff+: !ban, !unban, !modekle/sil, !vipekle/sil, !gel, !noktaekle/sil | 👑 Owner: !staffekle/sil, !reporttemizle")
        elif cmd == "!ls":
            s_str = ', '.join(f'@{x}' for x in self.roller['staff']) or 'Yok'
            m_str = ', '.join(f'@{x}' for x in self.roller['mod']) or 'Yok'
            v_str = ', '.join(f'@{x}' for x in self.roller['vip']) or 'Yok'
            await self.api.chat(f"👑 Owner: @{OWNER} | 🛡️ STAFF: {s_str} | 👮 MOD: {m_str} | 💎 VIP: {v_str}")
        elif cmd == "!report" and len(p) >= 3:
            g = user.username.lower()
            if time.time() - self.srep.get(g, 0) < 20:
                return await self.api.chat("⏳ 20 sn bekle.")
            hedef, sebep = p[1].lstrip("@"), " ".join(p[2:])
            k = {"id": len(self.rep) + 1, "tarih": datetime.now().strftime("%d.%m.%Y %H:%M"), "eden": user.username, "edilen": hedef, "sebep": sebep}
            self.rep.append(k)
            kaydet("reportlar.json", self.rep)
            self.srep[g] = time.time()
            rs = sum(1 for r in self.rep if r["edilen"].lower() == hedef.lower())
            dc(f"🚨 RAPOR (#{k['id']})", f"**Eden:** @{user.username}\n**Edilen:** @{hedef} ({rs}/5)\n**Sebep:** {sebep}", 15158332)
            await self.api.chat(f"✅ @{hedef} bildirildi ({rs}/5).")
            if rs >= 5 and (uid := await self.id_bul(hedef)):
                try:
                    await self.api.mute(uid, 900)
                    await self.api.chat(f"🔇🚨 @{hedef} 5 rapordan 15 DK SUSTURULDU!")
                except Exception:
                    pass
        elif cmd == "!reportlar" and yv >= 2:
            if not self.rep:
                return await self.api.chat("📭 Kayıtlı rapor yok.")
            for r in self.rep[-3:]:
                await self.api.chat(f"#{r['id']} @{r['eden']} -> @{r['edilen']}: {r['sebep']}")
        elif cmd == "!reporttemizle" and yv >= 4:
            self.rep = []
            kaydet("reportlar.json", self.rep)
            await self.api.chat("🗑️ Reportlar temizlendi.")
        elif cmd in ("!vipekle", "!vipsil", "!staffekle", "!staffsil", "!modekle", "!modsil") and arg:
            rol = "vip" if "vip" in cmd else ("staff" if "staff" in cmd else "mod")
            if (rol == "staff" and yv < 4) or (rol in ("vip", "mod") and yv < 3):
                return
            if "ekle" in cmd and arg.lower() not in self.roller[rol]:
                self.roller[rol].append(arg.lower())
                kaydet("roller.json", self.roller)
                await self.api.chat(f"✅ @{arg} artık {rol.upper()}!")
            elif "sil" in cmd and arg.lower() in self.roller[rol]:
                self.roller[rol].remove(arg.lower())
                kaydet("roller.json", self.roller)
                await self.api.chat(f"🗑️ @{arg} {rol.upper()}'dan silindi.")
        elif cmd == "!mute" and arg and yv >= 1 and (uid := await self.id_bul(arg)):
            dk = int(p[2]) if len(p) > 2 and p[2].isdigit() else 15
            if yv == 1 and dk > 15:
                return await self.api.chat("💎 VIP max 15 dk susturabilir!")
            try:
                await self.api.mute(uid, dk * 60)
                await self.api.chat(f"🔇 @{arg} {dk} dk susturuldu!")
            except Exception as e:
                await self.api.chat(f"⚠️ Hata: {e}")
        elif cmd == "!unmute" and yv >= 2 and arg and (uid := await self.id_bul(arg)):
            try:
                await self.api.mute(uid, 1)
                await self.api.chat(f"🔊 @{arg} susturması kaldırıldı!")
            except Exception as e:
                await self.api.chat(f"⚠️ Hata: {e}")
        elif cmd == "!kick" and yv >= 2 and arg and (uid := await self.id_bul(arg)):
            try:
                await self.api.kick(uid)
                await self.api.chat(f"👢 @{arg} odadan atıldı!")
            except Exception as e:
                await self.api.chat(f"⚠️ Hata: {e}")
        elif cmd == "!ban" and yv >= 3 and arg and (uid := await self.id_bul(arg)):
            try:
