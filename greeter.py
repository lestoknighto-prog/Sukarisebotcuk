        elif cmd == "!vipekle" and yv >= 3 and arg:
            if arg.lower() not in self.roller["vip"]: self.roller["vip"].append(arg.lower()); kaydet("roller.json", self.roller)
            await self.api.chat(f"💎 @{arg} artık VIP!")
        elif cmd == "!vipsil" and yv >= 3 and arg:
            if arg.lower() in self.roller["vip"]: self.roller["vip"].remove(arg.lower()); kaydet("roller.json", self.roller); await self.api.chat(f"🗑️ @{arg} VIP'ten silindi.")
        elif cmd == "!staffekle" and yv >= 4 and arg:
            if arg.lower() not in self.roller["staff"]: self.roller["staff"].append(arg.lower()); kaydet("roller.json", self.roller)
            await self.api.chat(f"🛡️ @{arg} artık STAFF!")
        elif cmd == "!staffsil" and yv >= 4 and arg:
            if arg.lower() in self.roller["staff"]: self.roller["staff"].remove(arg.lower()); kaydet("roller.json", self.roller); await self.api.chat(f"🗑️ @{arg} STAFF'tan silindi.")
        elif cmd == "!modekle" and yv >= 3 and arg:
            if arg.lower() not in self.roller["mod"]: self.roller["mod"].append(arg.lower()); kaydet("roller.json", self.roller)
            await self.api.chat(f"👮 @{arg} artık MOD!")
        elif cmd == "!modsil" and yv >= 3 and arg:
            if arg.lower() in self.roller["mod"]: self.roller["mod"].remove(arg.lower()); kaydet("roller.json", self.roller); await self.api.chat(f"🗑️ @{arg} MOD'dan silindi.")
        elif cmd == "!mute" and arg:
            if yv < 1: return await self.api.chat("❌ Yetkin yok.")
            uid = await self.id_bul(arg)
            if not uid: return await self.api.chat(f"❌ @{arg} odada bulunamadı.")
            dk = int(p[2]) if len(p) > 2 and p[2].isdigit() else 15
            if yv == 1 and dk > 15: return await self.api.chat("💎 VIP üyeler en fazla 15 dakika susturabilir!")
            try: await self.api.mute(uid, dk * 60); await self.api.chat(f"🔇 @{arg} {dk} dakika susturuldu!")
            except Exception as e: await self.api.chat(f"⚠️ Hata: {e}")
        elif cmd == "!unmute" and yv >= 2 and arg:
            uid = await self.id_bul(arg)
            if not uid: return await self.api.chat(f"❌ @{arg} odada bulunamadı.")
            try: await self.api.unmute(uid); await self.api.chat(f"🔊 @{arg} susturması kaldırıldı!")
            except Exception as e: await self.api.chat(f"⚠️ Hata: {e}")
        elif cmd in ("!kick", "!ban") and arg:
            if (cmd == "!kick" and yv < 2) or (cmd == "!ban" and yv < 3): return await self.api.chat("❌ Yetkin yok.")
            uid = await self.id_bul(arg)
            if not uid: return await self.api.chat(f"❌ @{arg} odada bulunamadı.")
            try: await getattr(self.api, cmd[1:])(uid); await self.api.chat(f"✅ @{arg} işlem başarılı ({cmd})!")
            except Exception as e: await self.api.chat(f"⚠️ Hata: {e}")
        elif cmd == "!unban" and yv >= 3 and arg:
            try: await self.api.unban(arg); await self.api.chat(f"🔓 @{arg} yasağı kaldırıldı!")
            except Exception as e: await self.api.chat(f"⚠️ Hata: {e}")

if __name__ == "__main__":
    BenimBotum().start()
