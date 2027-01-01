import os
import asyncio, logging, re
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application, CommandHandler, MessageHandler,
    CallbackQueryHandler, filters, ContextTypes
)
from telegram.error import TelegramError

# ===== تنظیمات =====
BOT_TOKEN = os.environ.get("BOT_TOKEN", "")
ADMIN_ID = 8486696127

logging.basicConfig(format="%(asctime)s - %(levelname)s - %(message)s", level=logging.INFO)

orders = {}
order_counter = 0

# ===== پنل‌های اصلی =====
PLANS = [
    ("⚡ پنل سرعت اقتصادی", "eco"),
    ("🚀 پنل سرعت قوی", "strong"),
    ("💎 پنل سرعت ممتاز", "premium"),
    ("💼 پنل بیزینس", "business"),
]

# ===== زیرمنوی پنل اقتصادی =====
ECO_PLANS = [
    ("۱۰ گیگ ۱ ماه - ۶۰ هزار", "eco_10g"),
    ("۲۰ گیگ ۱ ماه - ۱۱۰ هزار", "eco_20g"),
    ("۳۰ گیگ ۱ ماه - ۱۵۰ هزار", "eco_30g"),
]

# ===== زیرمنوی پنل قوی (بعداً کامل کن) =====
STRONG_PLANS = [
    ("۱۰ گیگ ۱ ماه - ۸۰ هزار", "strong_10g"),
    ("۲۰ گیگ ۱ ماه - ۱۴۰ هزار", "strong_20g"),
    ("۳۰ گیگ ۱ ماه - ۱۹۰ هزار", "strong_30g"),
]

# ===== زیرمنوی پنل ممتاز (بعداً کامل کن) =====
PREMIUM_PLANS = [
    ("۱۰ گیگ ۱ ماه - ۱۱۰ هزار", "premium_10g"),
    ("۲۰ گیگ ۱ ماه - ۱۹۰ هزار", "premium_20g"),
    ("۳۰ گیگ ۱ ماه - ۲۶۰ هزار", "premium_30g"),
]

# ===== زیرمنوی پنل بیزینس (بعداً کامل کن) =====
BUSINESS_PLANS = [
    ("۱۰ گیگ ۱ ماه - ۱۵۰ هزار", "business_10g"),
    ("۲۰ گیگ ۱ ماه - ۲۶۰ هزار", "business_20g"),
    ("۳۰ گیگ ۱ ماه - ۳۶۰ هزار", "business_30g"),
]

def is_admin(uid): return uid == ADMIN_ID

# ===== منوها =====
def main_menu():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("🛒 ثبت سفارش", callback_data="new_order")],
        [InlineKeyboardButton("📋 سفارش‌های من", callback_data="my_orders")],
        [InlineKeyboardButton("📞 پشتیبانی", callback_data="support")],
    ])

def plans_menu():
    keyboard = [[InlineKeyboardButton(name, callback_data=f"plan_{code}")] for name, code in PLANS]
    keyboard.append([InlineKeyboardButton("🔙 بازگشت", callback_data="back")])
    return InlineKeyboardMarkup(keyboard)

def eco_menu():
    keyboard = [[InlineKeyboardButton(name, callback_data=f"choose_{code}")] for name, code in ECO_PLANS]
    keyboard.append([InlineKeyboardButton("🔙 بازگشت", callback_data="new_order")])
    return InlineKeyboardMarkup(keyboard)

def strong_menu():
    keyboard = [[InlineKeyboardButton(name, callback_data=f"choose_{code}")] for name, code in STRONG_PLANS]
    keyboard.append([InlineKeyboardButton("🔙 بازگشت", callback_data="new_order")])
    return InlineKeyboardMarkup(keyboard)

def premium_menu():
    keyboard = [[InlineKeyboardButton(name, callback_data=f"choose_{code}")] for name, code in PREMIUM_PLANS]
    keyboard.append([InlineKeyboardButton("🔙 بازگشت", callback_data="new_order")])
    return InlineKeyboardMarkup(keyboard)

def business_menu():
    keyboard = [[InlineKeyboardButton(name, callback_data=f"choose_{code}")] for name, code in BUSINESS_PLANS]
    keyboard.append([InlineKeyboardButton("🔙 بازگشت", callback_data="new_order")])
    return InlineKeyboardMarkup(keyboard)

# ===== /start =====
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        f"سلام {update.effective_user.first_name}! 👋\n"
        "به ربات فروش کانفیگ خوش اومدی.\n\n"
        "برای ثبت سفارش روی دکمه زیر بزن:",
        reply_markup=main_menu()
    )

# ===== پردازش دکمه‌ها =====
async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    data = query.data

    if data == "new_order":
        await query.edit_message_text(
            "📦 پنل ثبت سفارش\n\n"
            "لطفاً پلن موردنظرت رو انتخاب کن:",
            reply_markup=plans_menu()
        )

    elif data == "plan_eco":
        await query.edit_message_text(
            "⚡ پنل سرعت اقتصادی\n\n"
            "لطفاً حجم موردنظرت رو انتخاب کن:",
            reply_markup=eco_menu()
        )

    elif data == "plan_strong":
        await query.edit_message_text(
            "لطفاً حجم موردنظرت رو انتخاب کن:",
            reply_markup=strong_menu()
        )

    elif data == "plan_premium":
        await query.edit_message_text(
            "💎 پنل سرعت ممتاز\n\n"
            "لطفاً حجم موردنظرت رو انتخاب کن:",
            reply_markup=premium_menu()
        )

    elif data == "plan_business":
        await query.edit_message_text(
            "💼 پنل بیزینس\n\n"
            "لطفاً حجم موردنظرت رو انتخاب کن:",
            reply_markup=business_menu()
        )

    elif data.startswith("choose_"):
        code = data.replace("choose_", "")
        all_plans = ECO_PLANS + STRONG_PLANS + PREMIUM_PLANS + BUSINESS_PLANS
        plan_name = next((n for n, c in all_plans if c == code), "نامشخص")
        context.user_data["selected_plan"] = plan_name
        context.user_data["awaiting_contact"] = True
        await query.edit_message_text(
            f"✅ پلن انتخابی: {plan_name}\n\n"
            "حالا لطفاً اسم و شماره تماس یا آیدی تلگرامت رو بفرست:"
        )

    elif data == "my_orders":
        uid = query.from_user.id
        user_orders = [o for o in orders.values() if o["user_id"] == uid]
        if not user_orders:
            await query.edit_message_text("📭 هنوز سفارشی ثبت نکردی.", reply_markup=main_menu())
            return
        text = "📋 سفارش‌های تو:\n\n"
        for oid, o in orders.items():
            if o["user_id"] == uid:
                text += f"🔖 #{oid} - {o['plan']} - وضعیت: {o['status']}\n"
        await query.edit_message_text(text, reply_markup=main_menu())

    elif data == "support":
        await query.edit_message_text(
            "📞 برای پشتیبانی به ادمین پیام بده:\n👤 @YourUsername",
            reply_markup=main_menu()
        )

    elif data == "back":
        await query.edit_message_text("منوی اصلی:", reply_markup=main_menu())

# ===== دریافت اطلاعات سفارش =====
async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id

    if context.user_data.get("awaiting_contact"):
        context.user_data["awaiting_contact"] = False
        plan = context.user_data.get("selected_plan", "نامشخص")
        contact = update.message.text

        global order_counter
        order_counter += 1
        oid = order_counter
        orders[oid] = {
            "user_id": uid,
            "plan": plan,
            "contact": contact,
            "status": "در انتظار تأیید"
        }

        await update.message.reply_text(
            f"✅ سفارش #{oid} ثبت شد!\n"
            f"📦 پلن: {plan}\n"
            f"📞 تماس: {contact}\n\n"
            "به زودی کانفیگ برات ارسال میشه. منتظر باش 🙏"
        )

        admin_text = (
            f"🔔 سفارش جدید #{oid}\n\n"
            f"👤 کاربر: {update.effective_user.first_name}\n"
            f"🆔 آیدی: `{uid}`\n"
            f"📦 پلن: {plan}\n"
            f"📞 تماس: {contact}\n\n"
            f"💡 برای ارسال کانفیگ، روی همین پیام ریپلای کن و لینک رو بفرست."
        )
        await context.bot.send_message(
            chat_id=ADMIN_ID,
            text=admin_text,
            parse_mode="Markdown"
        )
        return

    if is_admin(uid) and update.message.reply_to_message:
        reply_text = update.message.reply_to_message.text or ""
        m = re.search(r"سفارش جدید #(\d+)", reply_text)
        if m:
            oid = int(m.group(1))
            if oid in orders:
                target_uid = orders[oid]["user_id"]
                try:
                    await context.bot.send_message(
                        chat_id=target_uid,
                        text=f"✅ سفارش #{oid} تأیید شد!\n\n🔗 لینک کانفیگ شما:\n{update.message.text}"
                    )
                    orders[oid]["status"] = "ارسال شد ✅"
                    await update.message.reply_text(f"✅ کانفیگ برای سفارش #{oid} ارسال شد.")
                except TelegramError as e:
                    await update.message.reply_text(f"❌ خطا در ارسال به مشتری: {e}")
            else:
                await update.message.reply_text("❌ سفارش پیدا نشد.")
        else:
            await update.message.reply_text("❌ شماره سفارش در پیام ریپلای پیدا نشد.")

async def orders_list(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update.effective_user.id): return
    if not orders:
        await update.message.reply_text("📭 هیچ سفارشی نیست.")
        return
    text = "📋 همه سفارش‌ها:\n\n"
    for oid, o in orders.items():
        text += f"🔖 #{oid} | پلن: {o['plan']} | تماس: {o['contact']} | وضعیت: {o['status']}\n"
    await update.message.reply_text(text)

# ===== main =====
def main():
    app = Application.builder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("orders", orders_list))
    app.add_handler(CallbackQueryHandler(button_handler))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    print("Bot started!")
    app.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == "__main__":
    main()
