from telegram import Update
from telegram.ext import Updater, CommandHandler, CallbackContext
import json, os

TOKEN = "8003099138:AAEWndP7pPhKMAVJKIUR3MMnKjKNeSivrXI"
CHANNEL = "@smartsaverhub19"
REQUIRED_REF = 5

# ✅ ADMIN TELEGRAM NUMERIC ID
ADMINS = [2014762905]

def load_users():
    if not os.path.exists("users.json"):
        return {}
    with open("users.json","r") as f:
        return json.load(f)

def save_users(data):
    with open("users.json","w") as f:
        json.dump(data,f)

def is_joined(bot, user_id):
    try:
        m = bot.get_chat_member(CHANNEL, user_id)
        return m.status in ["member","administrator","creator"]
    except:
        return False

def start(update: Update, context: CallbackContext):
    user = update.effective_user
    users = load_users()
    ref = context.args[0] if context.args else None
    uid = str(user.id)

    if not is_joined(context.bot, user.id):
        update.message.reply_text(
            f"❌ Pehle channel join karo:\nhttps://t.me/{CHANNEL[1:]}"
        )
        return

    if uid not in users:
        users[uid] = {"ref": ref, "count": 0, "eligible": False}
        if ref and ref in users and ref != uid:
            users[ref]["count"] += 1
            if users[ref]["count"] >= REQUIRED_REF:
                users[ref]["eligible"] = True
        save_users(users)

    count = users[uid]["count"]

    if users[uid]["eligible"]:
        update.message.reply_text(
            "🎉 CONGRATULATIONS 🎉\n\n"
            "Aap 5 referrals complete kar chuke ho ✅\n"
            "⏳ Coupon bot se hi bheja jayega. Thoda wait karein."
        )
    else:
        update.message.reply_text(
            f"👋 Welcome {user.first_name}\n\n"
            f"🎯 Offer: 5 Refer = ₹1000 SHEIN Coupon\n\n"
            f"👥 Referrals: {count}/{REQUIRED_REF}\n\n"
            f"🔗 Your Referral Link:\n"
            f"https://t.me/{context.bot.username}?start={uid}\n\n"
            "⚠️ Fake / duplicate refer invalid honge"
        )

# 🔐 ADMIN COMMAND
# Usage: /sendcoupon USER_ID COUPONCODE
def send_coupon(update: Update, context: CallbackContext):
    if update.effective_user.id not in ADMINS:
        update.message.reply_text("❌ You are not authorized")
        return

    if len(context.args) < 2:
        update.message.reply_text("Usage:\n/sendcoupon USER_ID COUPONCODE")
        return

    user_id = context.args[0]
    coupon = " ".join(context.args[1:])

    users = load_users()
    if user_id not in users or not users[user_id]["eligible"]:
        update.message.reply_text("❌ User not eligible")
        return

    context.bot.send_message(
        chat_id=int(user_id),
        text=(
            "🎉 YOUR SHEIN COUPON 🎉\n\n"
            f"💳 Code: `{coupon}`\n\n"
            "🛒 Use it on SHEIN app\n"
            "🙏 Thanks for participating"
        ),
        parse_mode="Markdown"
    )

    users[user_id]["eligible"] = False
    save_users(users)
    update.message.reply_text("✅ Coupon sent successfully")

def main():
    updater = Updater(TOKEN)
    dp = updater.dispatcher
    dp.add_handler(CommandHandler("start", start))
    dp.add_handler(CommandHandler("sendcoupon", send_coupon))
    updater.start_polling()
    updater.idle()

if __name__ == "__main__":
    main()
