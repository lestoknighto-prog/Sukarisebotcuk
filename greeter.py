import json
import os
import random
import time
from datetime import datetime
from sukarisebot import Bot, Location, User

OWNER = "alo911"
ROL_DOSYASI = "roller.json"
REPORT_DOSYASI = "reportlar.json"
REPORT_SURESI = 20


def veri_yukle(dosya, varsayilan):
    if os.path.exists(dosya):
        with open(dosya, "r", encoding="utf-8") as f:
            return json.load(f)
    return varsayilan


def veri_kaydet(dosya, veri):
    with open(dosya, "w", encoding="utf-8") as f:
        json.dump(veri, f, ensure_ascii=False, indent=2)


class BenimBotum(Bot):
    def __init__(self):
        super().__init__()
        self.roller = veri_yukle(ROL_DOSYASI, {"staff": [], "mod": []})
        self.reportlar = veri_yukle(REPORT_DOSYASI, [])
        self.odadakiler = {}
        self.son_report_zamani = {}

    def yetki_seviyesi(self, username: str) -> int:
        u = username.lower()
        if u == OWNER:
            return 3
        if u in self.roller["staff"]:
            return 2
        if u in self.roller["mod"]:
            return 1
        return 0

    async def kullanici_id_bul(self, hedef_adi: str):
        hedef = hedef_adi.lstrip("@").lower()
        if hedef in self.odadakiler:
            return self.odadakiler[hedef].id
        if hasattr(self, "room") and hasattr(self.room, "users"):
            for u in self.room.users:
                if u.username.lower() == hedef:
                    return u.id
        return None

    async def on_start(self, session_metadata) -> None:
        print("✅ BOT ODAYA BAŞARIYLA BAĞLANDI!")

    async def on_user_join(self, user: User, position: Location) -> None:
        self.odadakiler[user.username.lower()] = user
        await self.api.chat(f"Hoş geldin @{user.username}! Komutlar için !help yaz.")

    async def on_user_leave(self, user: User) -> None:
        self.odadakiler.pop(user.username.lower(), None)

    async def on_chat(self, user: User, message: str) -> None:
        print(f"[SOHBET] {user.username}: {message}")
        self.odadakiler[user.username.lower()] = user
        msg = message.strip()
        if not msg.startswith("!"):
            return

        parcalar = msg.split()
        komut = parcalar[0].lower()
        arg = parcalar[1].lstrip("@") if len(parcalar) > 1 else ""
        seviye = self.yetki_seviyesi(user.username)

        if komut == "!help":
            await self.api.chat("Komutlar: !report @isim sebep | !ls | !roll | !dans | Mod+: !reportlar, !kick, !mute | Staff+: !ban, !unban, !modekle | Owner: !staffekle")

        elif komut == "!ls":
            staff_list = ", ".join(f"@{s}" for s in self.roller["staff"]) or "Yok"
            mod_list = ", ".join(f"@{m}" for m in self.roller["mod"]) or "Yok"
            await self.api.chat(f"Owner: @{OWNER} | STAFF: {staff_list} | MOD: {mod_list}")

        elif komut == "!roll":
            await self.api.chat(f"@{user.username} zar attı: {random.randint(1, 6)}")

        elif komut == "!dans":
            await self.api.send_emote("dance-macarena")

        elif komut == "!report":
            simdi = time.time()
            gonderen = user.username.lower()
            gecen_sure = simdi - self.son_report_zamani.get(gonderen, 0)

            if gecen_sure < REPORT_SURESI:
                kalan = int(REPORT_SURESI - gecen_sure)
                return await self.api.chat(f"@{user.username}, tekrar report için {kalan} sn bekle.")

            if len(parcalar) < 3:
                return await self.api.chat("Kullanım: !report @kullanici sebep")

            hedef_kisi = parcalar[1].lstrip("@")
            sebep = " ".join(parcalar[2:])
            tarih = datetime.now().strftime("%d.%m.%Y %H:%M")

            yeni_kayit = {
                "id": len(self.reportlar) + 1,
                "tarih": tarih,
                "eden": user.username,
                "edilen": hedef_kisi,
                "sebep": sebep,
            }
            self.reportlar.append(yeni_kayit)
            veri_kaydet(REPORT_DOSYASI, self.reportlar)
            self.son_report_zamani[gonderen] = simdi

            print(f"[REPORT #{yeni_kayit['id']}] {tarih} | @{user.username} -> @{hedef_kisi}: {sebep}")
            await self.api.chat(f"@{user.username}, @{hedef_kisi} bildirimin kaydedildi (#{yeni_kayit['id']}).")

        elif komut == "!reportlar":
            if seviye < 1:
                return await self.api.chat("Sadece MOD, STAFF ve OWNER görebilir.")
            if not self.reportlar:
                return await self.api.chat("Henüz report kaydı yok.")
            for r in self.reportlar[-3:]:
                await self.api.chat(f"#{r['id']} [{r['tarih']}] @{r['eden']} -> @{r['edilen']}: {r['sebep']}")

        elif komut == "!reporttemizle":
            if seviye < 3:
                return await self.api.chat("Sadece Owner temizleyebilir.")
            self.reportlar = []
            veri_kaydet(REPORT_DOSYASI, self.reportlar)
            await self.api.chat("Report kayıtları temizlendi.")

        elif komut == "!staffekle":
            if seviye < 3:
                return await self.api.chat("Sadece Owner kullanabilir.")
            if not arg:
                return await self.api.chat("Kullanım: !staffekle @kullanici")
            hedef = arg.lower()
            if hedef not in self.roller["staff"]:
                self.roller["staff"].append(hedef)
                veri_kaydet(ROL_DOSYASI, self.roller)
            await self.api.chat(f"@{arg} artık STAFF!")

        elif komut == "!staffsil":
            if seviye < 3:
                return await self.api.chat("Sadece Owner kullanabilir.")
            hedef = arg.lower()
            if hedef in self.roller["staff"]:
                self.roller["staff"].remove(hedef)
                veri_kaydet(ROL_DOSYASI, self.roller)
                await self.api.chat(f"@{arg} STAFF listesinden silindi.")

        elif komut == "!modekle":
            if seviye < 2:
                return await self.api.chat("Sadece Owner ve Staff kullanabilir.")
            if not arg:
                return await self.api.chat("Kullanım: !modekle @kullanici")
            hedef = arg.lower()
            if hedef not in self.roller["mod"]:
                self.roller["mod"].append(hedef)
                veri_kaydet(ROL_DOSYASI, self.roller)
            await self.api.chat(f"@{arg} artık MOD!")

        elif komut == "!modsil":
            if seviye < 2:
                return await self.api.chat("Sadece Owner ve Staff kullanabilir.")
            hedef = arg.lower()
            if hedef in self.roller["mod"]:
                self.roller["mod"].remove(hedef)
                veri_kaydet(ROL_DOSYASI, self.roller)
                await self.api.chat(f"@{arg} MOD listesinden silindi.")

        elif komut == "!kick":
            if seviye < 1:
                return await self.api.chat("Yetkin yok (MOD+).")
            if not arg:
                return await self.api.chat("Kullanım: !kick @kullanici")
            uid = await self.kullanici_id_bul(arg)
            if not uid:
                return await self.api.chat(f"@{arg} odada bulunamadı.")
            try:
                await self.api.kick(uid)
                await self.api.chat(f"@{arg} odadan atıldı!")
            except Exception as e:
                await self.api.chat(f"Kick hatası: {e}")

        elif komut == "!mute":
            if seviye < 1:
                return await self.api.chat("Yetkin yok (MOD+).")
            if not arg:
                return await self.api.chat("Kullanım: !mute @kullanici")
            uid = await self.kullanici_id_bul(arg)
            if not uid:
                return await self.api.chat(f"@{arg} odada bulunamadı.")
            try:
                await self.api.mute(uid)
                await self.api.chat(f"@{arg} susturuldu!")
            except Exception as e:
                await self.api.chat(f"Mute hatası: {e}")

        elif komut == "!ban":
            if seviye < 2:
                return await self.api.chat("Yetkin yok (STAFF+).")
            if not arg:
                return await self.api.chat("Kullanım: !ban @kullanici")
            uid = await self.kullanici_id_bul(arg)
            if not uid:
                return await self.api.chat(f"@{arg} odada bulunamadı.")
            try:
                await self.api.ban(uid)
                await self.api.chat(f"@{arg} yasaklandı!")
            except Exception as e:
                await self.api.chat(f"Ban hatası: {e}")

        elif komut == "!unban":
            if seviye < 2:
                return await self.api.chat("Yetkin yok (STAFF+).")
            if not arg:
                return await self.api.chat("Kullanım: !unban @kullanici")
            try:
                await self.api.unban(arg)
                await self.api.chat(f"@{arg} yasağı kaldırıldı!")
            except Exception as e:
                await self.api.chat(f"Unban hatası: {e}")


if __name__ == "__main__":
    BenimBotum().start()