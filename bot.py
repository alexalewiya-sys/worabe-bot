import logging
import os
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, CallbackQueryHandler, filters, ContextTypes

# ── CONFIG ──
BOT_TOKEN = os.environ.get("BOT_TOKEN", "YOUR_TOKEN_HERE")
ADMIN_CHAT_ID = os.environ.get("ADMIN_CHAT_ID", "")  # Super Admin Telegram Chat ID

logging.basicConfig(format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO)
logger = logging.getLogger(__name__)

# ── FAKE DB (memory) ──
applications = {}  # ref_num -> data

def gen_ref():
    import random, string
    return "WRB-2025-" + ''.join(random.choices(string.digits, k=5))

# ── /start ──
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    keyboard = [
        [InlineKeyboardButton("📋 አዲስ ID ጠይቅ", callback_data="new_id")],
        [InlineKeyboardButton("🔄 ID አድስ", callback_data="renew_id")],
        [InlineKeyboardButton("🔍 ሁኔታ ፈትሽ", callback_data="check_status")],
        [InlineKeyboardButton("ℹ️ ስለ እኛ", callback_data="about")],
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.message.reply_text(
        f"👋 ሰላም {user.first_name}!\n\n"
        "🇪🇹 *ወራቤ ከተማ አስተዳደር*\n"
        "*ዲጂታል መታወቂያ ስርዓት*\n\n"
        "ምን አገልግሎት ይፈልጋሉ?",
        parse_mode="Markdown",
        reply_markup=reply_markup
    )

# ── CALLBACK HANDLER ──
async def button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    data = query.data

    if data == "new_id":
        await query.edit_message_text(
            "📋 *አዲስ መታወቂያ ማወጣት*\n\n"
            "✅ ቅድመ መስፈርቶች:\n"
            "• ቀበሌ ላይ ቢያንስ *06 ወር* ኖርተው መሆን\n"
            "• ከጎጥ አመራር ደብዳቤ\n"
            "• 03 ምስክሮች (የቀበሌ ID ያላቸው)\n"
            "• የክፍያ ደረሰኝ (50 ብር)\n\n"
            "📌 ለማመልከት ወደ ዌብሳይቱ ሂዱ:\n"
            "🌐 worabe-digital-id.com\n\n"
            "ወይም ስምዎን ይፃፉ ➡️",
            parse_mode="Markdown"
        )
        context.user_data["step"] = "new_id_name"

    elif data == "renew_id":
        await query.edit_message_text(
            "🔄 *ነባር መታወቂያ ማደስ*\n\n"
            "✅ የሚያስፈልጉ ሰነዶች:\n"
            "• ነባር ID ፊትና ጀርባ ፎቶ\n"
            "• አዲስ ፎቶ\n"
            "• የክፍያ ደረሰኝ (50 ብር)\n\n"
            "ነባር ID ቁጥርዎን ይፃፉ ➡️",
            parse_mode="Markdown"
        )
        context.user_data["step"] = "renew_id_num"

    elif data == "check_status":
        await query.edit_message_text(
            "🔍 *ሁኔታ ፈትሽ*\n\n"
            "የዋቢ ቁጥርዎን ይፃፉ\n"
            "_(ምሳሌ: WRB-2025-04821)_",
            parse_mode="Markdown"
        )
        context.user_data["step"] = "check_status"

    elif data == "about":
        keyboard = [[InlineKeyboardButton("🔙 ተመለስ", callback_data="back_home")]]
        await query.edit_message_text(
            "ℹ️ *ስለ ወራቤ ዲጂታል ID ስርዓት*\n\n"
            "📍 ማዕከላዊ ኢትዮጵያ ክልል\n"
            "ስልጤ ዞን፣ ወራቤ ከተማ አስተዳደር\n\n"
            "📞 0916 478 643\n"
            "📧 menurumer8@gmail.com\n"
            "🤖 @WorabeDigitalID_bot\n\n"
            "⏰ የሥራ ሰዓት: ሰ.ሰ. 01:00–11:00\n"
            "ሰኞ — ዓርብ",
            parse_mode="Markdown",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )

    elif data == "back_home":
        keyboard = [
            [InlineKeyboardButton("📋 አዲስ ID ጠይቅ", callback_data="new_id")],
            [InlineKeyboardButton("🔄 ID አድስ", callback_data="renew_id")],
            [InlineKeyboardButton("🔍 ሁኔታ ፈትሽ", callback_data="check_status")],
            [InlineKeyboardButton("ℹ️ ስለ እኛ", callback_data="about")],
        ]
        await query.edit_message_text(
            "🇪🇹 *ወራቤ ዲጂታል ID ስርዓት*\n\nምን አገልግሎት ይፈልጋሉ?",
            parse_mode="Markdown",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )

    elif data.startswith("approve_"):
        ref = data.replace("approve_", "")
        if ref in applications:
            applications[ref]["status"] = "approved"
            user_chat_id = applications[ref].get("chat_id")
            name = applications[ref].get("name", "ደንበኛ")
            kebele = applications[ref].get("kebele", "—")
            # Notify applicant
            if user_chat_id:
                try:
                    await context.bot.send_message(
                        chat_id=user_chat_id,
                        text=f"✅ *ማመልከቻዎ ፀድቋል!*\n\n"
                             f"👤 ስም: {name}\n"
                             f"🏘️ ቀበሌ: {kebele}\n"
                             f"📋 ዋቢ ቁጥር: {ref}\n\n"
                             f"🪪 ዲጂታል IDዎ ተዘጋጅቷል!\n"
                             f"ወደ ዌብሳይቱ ሂደው ያውርዱ ወይም ያትሙ።\n\n"
                             f"🌐 worabe-digital-id.com",
                        parse_mode="Markdown"
                    )
                except Exception as e:
                    logger.error(f"Error notifying user: {e}")
            await query.edit_message_text(
                f"✅ ጥያቄ {ref} ፀድቋል!\n👤 {name} ወደ Telegram ተነግሯቸዋል።"
            )
        else:
            await query.edit_message_text("❌ ዋቢ ቁጥሩ አልተገኘም።")

    elif data.startswith("reject_"):
        ref = data.replace("reject_", "")
        if ref in applications:
            applications[ref]["status"] = "rejected"
            user_chat_id = applications[ref].get("chat_id")
            name = applications[ref].get("name", "ደንበኛ")
            if user_chat_id:
                try:
                    await context.bot.send_message(
                        chat_id=user_chat_id,
                        text=f"❌ *ማመልከቻዎ ተቀቧል*\n\n"
                             f"👤 ስም: {name}\n"
                             f"📋 ዋቢ ቁጥር: {ref}\n\n"
                             f"ምክንያት: ሰነዶቹ ሙሉ አይደሉም ወይም ትክክል አይደሉም።\n"
                             f"እባክዎ ሰነዶቹን አስተካክለው እንደገና ያመልክቱ።\n\n"
                             f"📞 0916 478 643",
                        parse_mode="Markdown"
                    )
                except Exception as e:
                    logger.error(f"Error notifying user: {e}")
            await query.edit_message_text(f"❌ ጥያቄ {ref} ተቀቧል! {name} ተነግሯቸዋል።")

# ── MESSAGE HANDLER ──
async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text
    step = context.user_data.get("step", "")
    user = update.effective_user
    chat_id = update.effective_chat.id

    if step == "new_id_name":
        context.user_data["name"] = text
        context.user_data["step"] = "new_id_kebele"
        keyboard = [
            [InlineKeyboardButton("ቀበሌ 01", callback_data="kb_01"),
             InlineKeyboardButton("ቀበሌ 02", callback_data="kb_02"),
             InlineKeyboardButton("ቀበሌ 03", callback_data="kb_03")],
        ]
        await update.message.reply_text(
            f"👤 ስም: *{text}*\n\nቀበሌ ይምረጡ:",
            parse_mode="Markdown",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )

    elif step == "new_id_phone":
        context.user_data["phone"] = text
        context.user_data["step"] = "new_id_docs"
        await update.message.reply_text(
            "📎 *ሰነዶች*\n\n"
            "የሚከተሉትን ፎቶዎች ወይም PDF ፋይሎች ይላኩ:\n\n"
            "1️⃣ የፎቶ ምስልዎ (ፓስፖርት ሳይዝ)\n"
            "2️⃣ ከጎጥ አመራር ደብዳቤ\n"
            "3️⃣ ምስክሮች ID ስካን\n"
            "4️⃣ የክፍያ ደረሰኝ\n\n"
            "አሁን ፎቶዎቹን አንድ በአንድ ይላኩ 👇",
            parse_mode="Markdown"
        )

    elif step == "check_status":
        ref = text.strip().upper()
        if ref in applications:
            app = applications[ref]
            status_emoji = "⏱" if app["status"] == "pending" else "✅" if app["status"] == "approved" else "❌"
            status_text = "በግምገማ ላይ" if app["status"] == "pending" else "ፀድቋል" if app["status"] == "approved" else "ተቀቧል"
            await update.message.reply_text(
                f"📋 *ሁኔታ ሪፖርት*\n\n"
                f"🔢 ዋቢ ቁጥር: `{ref}`\n"
                f"👤 ስም: {app.get('name','—')}\n"
                f"🏘️ ቀበሌ: {app.get('kebele','—')}\n"
                f"📅 ቀን: {app.get('date','—')}\n"
                f"ሁኔታ: {status_emoji} *{status_text}*",
                parse_mode="Markdown"
            )
        else:
            await update.message.reply_text(
                f"❌ *{ref}* የሚባል ዋቢ ቁጥር አልተገኘም።\n\n"
                "እባክዎ ቁጥሩን ያረጋግጡ ወይም:\n"
                "📞 0916 478 643",
                parse_mode="Markdown"
            )
        context.user_data["step"] = ""

    elif step == "renew_id_num":
        context.user_data["old_id"] = text
        context.user_data["step"] = "renew_docs"
        await update.message.reply_text(
            f"🔄 ነባር ID: *{text}*\n\n"
            "አሁን የሚከተሉትን ፎቶዎች ይላኩ:\n\n"
            "1️⃣ ነባር ID ፊት\n"
            "2️⃣ ነባር ID ጀርባ\n"
            "3️⃣ አዲስ ፎቶ\n"
            "4️⃣ የክፍያ ደረሰኝ",
            parse_mode="Markdown"
        )

    else:
        # Default — show menu
        keyboard = [
            [InlineKeyboardButton("📋 አዲስ ID ጠይቅ", callback_data="new_id")],
            [InlineKeyboardButton("🔄 ID አድስ", callback_data="renew_id")],
            [InlineKeyboardButton("🔍 ሁኔታ ፈትሽ", callback_data="check_status")],
            [InlineKeyboardButton("ℹ️ ስለ እኛ", callback_data="about")],
        ]
        await update.message.reply_text(
            "🇪🇹 *ወራቤ ዲጂታል ID ስርዓት*\n\nምን አገልግሎት ይፈልጋሉ?",
            parse_mode="Markdown",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )

# ── KEBELE SELECTION ──
async def kebele_select(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    kb_map = {"kb_01": "ቀበሌ 01", "kb_02": "ቀበሌ 02", "kb_03": "ቀበሌ 03"}
    kebele = kb_map.get(query.data, "—")
    context.user_data["kebele"] = kebele
    context.user_data["step"] = "new_id_phone"
    await query.edit_message_text(
        f"🏘️ ቀበሌ: *{kebele}*\n\nስልክ ቁጥርዎን ይፃፉ (09XXXXXXXX):",
        parse_mode="Markdown"
    )

# ── PHOTO/DOC HANDLER ──
async def handle_document(update: Update, context: ContextTypes.DEFAULT_TYPE):
    step = context.user_data.get("step", "")
    user = update.effective_user
    chat_id = update.effective_chat.id

    docs = context.user_data.get("docs", [])
    docs.append("received")
    context.user_data["docs"] = docs
    count = len(docs)

    if step in ["new_id_docs", "renew_docs"]:
        if count < 4:
            await update.message.reply_text(
                f"✅ ሰነድ {count}/4 ተቀብሏል!\n\n"
                f"{'📎 ቀሪ: ' + str(4-count) + ' ሰነዶች ይላኩ' if count < 4 else ''}",
                parse_mode="Markdown"
            )
        else:
            # All 4 docs received — create application
            import datetime
            ref = gen_ref()
            name = context.user_data.get("name", user.first_name)
            kebele = context.user_data.get("kebele", "—")
            phone = context.user_data.get("phone", "—")
            old_id = context.user_data.get("old_id", "")
            svc = "ነባር ID ማደስ" if step == "renew_docs" else "አዲስ ID"

            applications[ref] = {
                "name": name,
                "kebele": kebele,
                "phone": phone,
                "status": "pending",
                "date": datetime.datetime.now().strftime("%d/%m/%Y"),
                "chat_id": chat_id,
                "service": svc
            }

            # Confirm to user
            await update.message.reply_text(
                f"🎉 *ማመልከቻ ተቀብሏል!*\n\n"
                f"👤 ስም: {name}\n"
                f"🏘️ ቀበሌ: {kebele}\n"
                f"📞 ስልክ: {phone}\n"
                f"🗂️ አገልግሎት: {svc}\n"
                f"📋 ዋቢ ቁጥር: `{ref}`\n\n"
                f"⏱ ሁኔታ: በግምገማ ላይ\n\n"
                f"ምላሽ ሲደርስ ወደዚሁ Telegram ይላካሎ!\n"
                f"ሁኔታ ለማወቅ /status_{ref} ይፃፉ",
                parse_mode="Markdown"
            )

            # Notify admin
            if ADMIN_CHAT_ID:
                keyboard = [
                    [InlineKeyboardButton(f"✅ አጽድቅ", callback_data=f"approve_{ref}"),
                     InlineKeyboardButton(f"❌ ቀቡ", callback_data=f"reject_{ref}")]
                ]
                try:
                    await context.bot.send_message(
                        chat_id=ADMIN_CHAT_ID,
                        text=f"🔔 *አዲስ ጥያቄ ገብቷል!*\n\n"
                             f"📋 ዋቢ: `{ref}`\n"
                             f"👤 ስም: {name}\n"
                             f"🏘️ ቀበሌ: {kebele}\n"
                             f"📞 ስልክ: {phone}\n"
                             f"🗂️ አገልግሎት: {svc}\n"
                             f"👤 Telegram: @{user.username or 'N/A'}",
                        parse_mode="Markdown",
                        reply_markup=InlineKeyboardMarkup(keyboard)
                    )
                except Exception as e:
                    logger.error(f"Admin notify error: {e}")

            # Reset
            context.user_data.clear()
    else:
        await update.message.reply_text("✅ ፋይሉ ተቀብሏል!")

# ── MAIN ──
def main():
    app = Application.builder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(kebele_select, pattern="^kb_"))
    app.add_handler(CallbackQueryHandler(button))
    app.add_handler(MessageHandler(filters.PHOTO | filters.Document.ALL, handle_document))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    logger.info("Bot started!")
    app.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == "__main__":
    main()
