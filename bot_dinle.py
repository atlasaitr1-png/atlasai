import asyncio
import sys
sys.path.insert(0, "/app")
from font_indir import fontlari_indir
fontlari_indir()
import json
import os
from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import Application, CallbackQueryHandler, CommandHandler, ContextTypes
from instagrapi import Client

BOT_TOKEN = os.getenv("BOT_TOKEN")
CHAT_ID = os.getenv("CHAT_ID")
SESSION_DOSYASI = "/Users/mustafagundogdu/Desktop/atlas_ai/instagram_session.json"
BILGILER_DOSYA = "/Users/mustafagundogdu/Desktop/atlas_ai/bilgiler.json"
KULLANILAN_DOSYA = "/Users/mustafagundogdu/Desktop/atlas_ai/kullanilan.json"

def bugunun_bilgisi():
    with open(BILGILER_DOSYA, "r", encoding="utf-8") as f:
        bilgiler = json.load(f)
    
    if os.path.exists(KULLANILAN_DOSYA):
        with open(KULLANILAN_DOSYA, "r") as f:
            kullanilan = json.load(f)
    else:
        kullanilan = []
    
    kalan = [b for i, b in enumerate(bilgiler) if i not in kullanilan]
    
    if not kalan:
        kullanilan = []
        kalan = bilgiler
    
    bugun_index = bilgiler.index(kalan[0])
    kullanilan.append(bugun_index)
    
    with open(KULLANILAN_DOSYA, "w") as f:
        json.dump(kullanilan, f)
    
    return kalan[0]

async def gonder_komutu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if str(update.effective_chat.id) != CHAT_ID:
        return
    
    await update.message.reply_text("🔄 Hazırlanıyor...")
    
    try:
        # Bilgi al
        import sys
        sys.path.insert(0, '/Users/mustafagundogdu/Desktop/atlas_ai')
        from ilginc_bilgi import gorsel_olustur, pexels_gorsel_indir
        
        bilgi_data = bugunun_bilgisi()
        bilgi = bilgi_data["bilgi"]
        arama = bilgi_data["arama"]
        
        # Görsel oluştur
        gorsel = gorsel_olustur(bilgi, arama, "/tmp/bugun_bilgi.png")
        
        # Telegram'a gönder
        mesaj = f"📖 *İlginç Bilgi*\n\n{bilgi}"
        keyboard = [[
            InlineKeyboardButton("✅ Onayla & Paylaş", callback_data="onayla_bilgi"),
            InlineKeyboardButton("❌ Reddet", callback_data="reddet_bilgi"),
        ]]
        
        with open(gorsel, "rb") as f:
            await context.bot.send_photo(
                chat_id=CHAT_ID,
                photo=f,
                caption=mesaj,
                parse_mode="Markdown",
                reply_markup=InlineKeyboardMarkup(keyboard)
            )
        
        context.bot_data["bilgi"] = bilgi
        await update.message.reply_text("✅ Onay bekleniyor!")
        
    except Exception as e:
        await update.message.reply_text(f"❌ Hata: {e}")

async def buton_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    
    if query.data == "onayla_bilgi":
        await query.edit_message_caption(caption="⏳ Instagram'a yükleniyor...")
        try:
            cl = Client()
            cl.load_settings(SESSION_DOSYASI)
            bilgi = context.bot_data.get("bilgi", "")
            cl.photo_upload(
                "/tmp/bugun_bilgi.png",
                caption=f"📖 Bunu biliyor muydun?\n\n{bilgi}\n\n#ilginçbilgiler #biliyormuydun #günlükbilgi #ilginçgerçekler #keşfet"
            )
            await query.edit_message_caption(caption="✅ Instagram'a paylaşıldı! 🎉")
            print("✅ Paylaşıldı!")
        except Exception as e:
            await query.edit_message_caption(caption=f"❌ Hata: {e}")
    else:
        await query.edit_message_caption(caption="❌ Reddedildi.")

async def main():
    print("🤖 Bot başlatıldı!")
    print("📱 Telegram'dan /gonder yazarak paylaşım yapabilirsiniz.")
    
    app = Application.builder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("gonder", gonder_komutu))
    app.add_handler(CallbackQueryHandler(buton_handler))
    
    async with app:
        await app.start()
        await app.updater.start_polling()
        await asyncio.Event().wait()

if __name__ == "__main__":
    asyncio.run(main())
