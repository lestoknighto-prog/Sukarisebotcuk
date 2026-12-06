
threading.Thread(target=lambda: HTTPServer(("0.0.0.0", int(os.environ.get("PORT", 10000))), Ping).serve_forever(), daemon=True).start()

OWNER, VIP_SINIR = "alo911", 500000
SABIT_STAFF = []
WEBHOOK = "https://discord.com"
OWNER, VIP_SINIR, SABIT_STAFF, WEBHOOK = "alo911", 500000, [], "https://discord.com"

def dc(b, m, r=3447003):
    v = {"embeds": [{"title": b, "description": m, "color": r, "footer": {"text": datetime.now().strftime("%d.%m.%Y %H:%M")}}]}
@@ -27,9 +25,7 @@ def __init__(self):
        self.roller = yukle("roller.json", {"staff": list(SABIT_STAFF), "mod": [], "vip": []})
        for s in SABIT_STAFF:
            if s.lower() not in self.roller["staff"]: self.roller["staff"].append(s.lower())
        self.bagis, self.rep, self.oda, self.srep = yukle("bagislar.json", {}), yukle("reportlar.json", []), {}, {}
        self.konumlar = {}
        self.noktalar = []
        self.bagis, self.rep, self.oda, self.srep, self.konumlar, self.noktalar = yukle("bagislar.json", {}), yukle("reportlar.json", []), {}, {}, {}, []

    def yetki(self, u):
        u = u.lower()
@@ -40,34 +36,20 @@ async def id_bul(self, isim):
        return self.oda[h].id if h in self.oda else next((u.id for u in getattr(getattr(self, "room", None), "users", []) if u.username.lower() == h), None)

    async def yurut(self, hedef: Location):
        if hasattr(self.api, "walk"):
            await self.api.walk(hedef)
        elif hasattr(self.api, "move"):
            await self.api.move(hedef)
        if hasattr(self.api, "walk"): await self.api.walk(hedef)
        elif hasattr(self.api, "move"): await self.api.move(hedef)

    async def dongu(self):
        dans = ["dance-macarena", "dance-tiktok8", "dance-blackpink", "dance-tiktok2", "emote-wave"]
        adim = 0
        dans, adim = ["dance-macarena", "dance-tiktok8", "dance-blackpink", "dance-tiktok2", "emote-wave"], 0
        while True:
            await asyncio.sleep(8)
            adim += 1
            await asyncio.sleep(8); adim += 1
            try:
                if adim % 2 == 0:
                    if self.noktalar:
                        await self.yurut(random.choice(self.noktalar))
                    else:
                        x = round(random.uniform(2.0, 18.0), 1)
                        z = round(random.uniform(2.0, 18.0), 1)
                        await self.yurut(Location(x, 0.0, z))
                else:
                    await self.api.send_emote(random.choice(dans))
            except Exception:
                pass
                if adim % 2 == 0: await self.yurut(random.choice(self.noktalar) if self.noktalar else Location(round(random.uniform(2.0, 18.0), 1), 0.0, round(random.uniform(2.0, 18.0), 1)))
                else: await self.api.send_emote(random.choice(dans))
            except Exception: pass

    async def on_start(self, sm): dc("🟢 Bot Aktif (7/24)", "ASKODASIBOT aktif!", 3066993); asyncio.create_task(self.dongu())

    async def on_user_move(self, user: User, pos: Location):
        self.konumlar[user.username.lower()] = pos
    async def on_user_move(self, user: User, pos: Location): self.konumlar[user.username.lower()] = pos

    async def on_user_join(self, user: User, pos: Location):
        u = user.username; self.oda[u.lower()], self.konumlar[u.lower()], yv = user, pos, self.yetki(u); dc("📥 Katıldı", f"**@{u}** girdi.", 3066993)
@@ -89,7 +71,7 @@ async def on_chat(self, user: User, message: str):
        dc(f"💬 @{user.username}", message, 3447003); self.oda[user.username.lower()] = user
        if not message.strip().startswith("!"): return
        p = message.strip().split(); cmd = p[0].lower(); arg = p[1].lstrip("@") if len(p) > 1 else ""; yv = self.yetki(user.username)
        if cmd == "!help": await self.api.chat("📜 !report @isim sebep (5 rep=Oto Mute) | !ls | 💎 VIP: !mute (max 15dk) | 👮 Mod+: !kick, !unmute, !reportlar | 🛡️ Staff+: !ban, !unban, !modekle/sil, !vipekle/sil, !giyin, !gel, !noktaekle/sil | 👑 Owner: !staffekle/sil, !reporttemizle")
        if cmd == "!help": await self.api.chat("📜 !report @isim sebep | !ls | 💎 VIP: !mute | 👮 Mod+: !kick, !unmute, !reportlar | 🛡️ Staff+: !ban, !unban, !modekle/sil, !vipekle/sil, !giyin, !gel, !noktaekle/sil | 👑 Owner: !staffekle/sil, !reporttemizle")
        elif cmd == "!ls": await self.api.chat(f"👑 Owner: @{OWNER} | 🛡️ STAFF: {', '.join(f'@{x}' for x in self.roller['staff']) or 'Yok'} | 👮 MOD: {', '.join(f'@{x}' for x in self.roller['mod']) or 'Yok'} | 💎 VIP: {', '.join(f'@{x}' for x in self.roller['vip']) or 'Yok'}")
        elif cmd == "!report" and len(p) >= 3:
            g = user.username.lower()
@@ -124,16 +106,16 @@ async def on_chat(self, user: User, message: str):
            try: await self.api.unban(arg); await self.api.chat(f"🔓 @{arg} yasağı kalktı!")
            except Exception as e: await self.api.chat(f"⚠️ Hata: {e}")
        elif cmd == "!giyin" and yv >= 3:
            try: kiyafet = await self.api.outfit_of(user.id); await self.api.wear(kiyafet); await self.api.chat(f"👔✨ @{user.username} kıyafetlerin üzerime kopyalandı!")
            try: await self.api.wear(await self.api.outfit_of(user.id)); await self.api.chat(f"👔✨ @{user.username} kıyafetlerin üzerime kopyalandı!")
            except Exception as e: await self.api.chat(f"⚠️ Kıyafet hatası: {e}")
        elif cmd == "!gel" and yv >= 3:
            try:
                pos = self.konumlar.get(user.username.lower())
                if pos: await self.yurut(pos); await self.api.chat("🏃‍♂️ Geldim!")
                else: await self.api.chat("⚠️ Önce odada bir adım at ki konumunu göreyim!")
            except Exception as e:
                metotlar = [m for m in dir(self.api) if "walk" in m.lower() or "move" in m.lower() or "pos" in m.lower()]
                await self.api.chat(f"⚠️ Hata: {e} | Metotlar: {', '.join(metotlar)}")
                if pos := self.konumlar.get(user.username.lower()): await self.yurut(pos); await self.api.chat("🏃‍♂️ Geldim!")
                else: await self.api.chat("⚠️ Önce odada bir adım at!")
            except Exception as e: await self.api.chat(f"⚠️ Hata: {e}")
        elif cmd == "!noktaekle" and yv >= 3:
            pos = self.konumlar.get(user.username.lower())
            if pos: self.noktalar.append(pos); await self.api.chat(f"📍 Yürüme noktası eklendi! (Toplam: {len(self.noktalar)} nokta)")
            if pos := self.konumlar.get(user.username.lower()): self.noktalar.append(pos); await self.api.chat(f"📍 Nokta eklendi ({len(self.noktalar)})")
            else: await self.api.chat("⚠️ Önce odada bir adım at!")
        elif cmd == "!noktasil" and yv >= 3: self.noktalar.clear(); await self.api.chat("🗑️ Noktalar silindi!")

BenimBotum().start()
