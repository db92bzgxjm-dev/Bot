import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, MessageHandler, filters, ContextTypes, ConversationHandler

BOT_TOKEN = “7722438416:AAHABwUMp0i5JITldnINzX4EHfGNhgTGAbA”
MANAGER_CHAT_ID = “706191691”
W = 0
logging.basicConfig(level=logging.INFO)

CAT = {
“L1”: {“n”: “Etiketka 58x40”, “p”: 120, “u”: “rulon”},
“L2”: {“n”: “Etiketka 40x25”, “p”: 90, “u”: “rulon”},
“L3”: {“n”: “Etiketka 100x150”, “p”: 200, “u”: “rulon”},
“R1”: {“n”: “Lenta 57x40”, “p”: 35, “u”: “rulon”},
“R2”: {“n”: “Lenta 80x60”, “p”: 55, “u”: “rulon”},
“R3”: {“n”: “Lenta 57x40 x10”, “p”: 300, “u”: “upakovka”},
“R4”: {“n”: “Lenta 80x60 x10”, “p”: 480, “u”: “upakovka”},
}

def gi(i):
return CAT.get(i)

def mkb():
return InlineKeyboardMarkup([
[InlineKeyboardButton(“Etiketki”, callback_data=“cat1”),
InlineKeyboardButton(“Lenta”, callback_data=“cat2”)],
[InlineKeyboardButton(“Moy zakaz”, callback_data=“view”),
InlineKeyboardButton(“Kontakty”, callback_data=“contact”)],
])

def ckb(t):
ids = [“L1”, “L2”, “L3”] if t == “cat1” else [“R1”, “R2”, “R3”, “R4”]
b = [[InlineKeyboardButton(CAT[i][“n”] + “ “ + str(CAT[i][“p”]) + “grn”, callback_data=“i_” + i)] for i in ids]
b.append([InlineKeyboardButton(“Nazad”, callback_data=“menu”)])
return InlineKeyboardMarkup(b)

def ct(c):
if not c:
return “Korzina pusta”
t = “Zakaz:\n”
s = 0
for k, qty in c.items():
i = gi(k)
if i:
sub = i[“p”] * qty
s += sub
t += i[“n”] + “ x” + str(qty) + “ = “ + str(sub) + “\n”
return t + “Itogo: “ + str(s) + “ grn”

async def start(u, c):
c.user_data.setdefault(“cart”, {})
await u.message.reply_text(“Magazin etiketok i chековой lenty!”, reply_markup=mkb())

async def cb(u, c):
q = u.callback_query
await q.answer()
d = q.data
c.user_data.setdefault(“cart”, {})
if d == “menu”:
await q.edit_message_text(“Viberite:”, reply_markup=mkb())
elif d in [“cat1”, “cat2”]:
await q.edit_message_text(“Tovary:”, reply_markup=ckb(d))
elif d.startswith(“i_”):
i = gi(d[2:])
kb = InlineKeyboardMarkup([
[InlineKeyboardButton(“1”, callback_data=“q_1_” + d[2:]),
InlineKeyboardButton(“2”, callback_data=“q_2_” + d[2:]),
InlineKeyboardButton(“5”, callback_data=“q_5_” + d[2:]),
InlineKeyboardButton(“10”, callback_data=“q_10_” + d[2:])],
[InlineKeyboardButton(“Nazad”, callback_data=“menu”)]
])
await q.edit_message_text(i[“n”] + “ “ + str(i[“p”]) + “ grn/” + i[“u”] + “ Kol-vo:”, reply_markup=kb)
elif d.startswith(“q_”):
p = d.split(”_”)
qty = int(p[1])
iid = p[2]
cart = c.user_data[“cart”]
cart[iid] = cart.get(iid, 0) + qty
await q.edit_message_text(“Dobavleno x” + str(qty) + “\n” + ct(cart), reply_markup=InlineKeyboardMarkup([
[InlineKeyboardButton(“Oformit zakaz”, callback_data=“checkout”),
InlineKeyboardButton(“Menu”, callback_data=“menu”)]
]))
elif d == “view”:
cart = c.user_data.get(“cart”, {})
r = [[InlineKeyboardButton(“Oformit zakaz”, callback_data=“checkout”)],
[InlineKeyboardButton(“Ochistit”, callback_data=“clear”)],
[InlineKeyboardButton(“Menu”, callback_data=“menu”)]]
if not cart:
r = [[InlineKeyboardButton(“Menu”, callback_data=“menu”)]]
await q.edit_message_text(ct(cart), reply_markup=InlineKeyboardMarkup(r))
elif d == “clear”:
c.user_data[“cart”] = {}
await q.edit_message_text(“Ochisteno”, reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton(“Menu”, callback_data=“menu”)]]))
elif d == “contact”:
await q.edit_message_text(“Manager: @vash_manager\nTel: +380XXXXXXXXX”, reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton(“Menu”, callback_data=“menu”)]]))
elif d == “checkout”:
cart = c.user_data.get(“cart”, {})
if not cart:
await q.edit_message_text(“Korzina pusta!”, reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton(“Menu”, callback_data=“menu”)]]))
return
await q.edit_message_text(ct(cart) + “\nNapishite vash telefon:”)
return W

async def gc(u, c):
phone = u.message.text
cart = c.user_data.get(“cart”, {})
user = u.effective_user
t = “Noviy zakaz!\nKlient: “ + user.full_name + “\nTel: “ + phone + “\n” + ct(cart)
await c.bot.send_message(chat_id=MANAGER_CHAT_ID, text=t)
c.user_data[“cart”] = {}
await u.message.reply_text(“Zakaz prinyat! Menedzher svyazhetsya s vami.”, reply_markup=mkb())
return -1

def main():
app = Application.builder().token(BOT_TOKEN).build()
conv = ConversationHandler(
entry_points=[CallbackQueryHandler(cb, pattern=”^checkout$”)],
states={W: [MessageHandler(filters.TEXT & ~filters.COMMAND, gc)]},
fallbacks=[],
)
app.add_handler(CommandHandler(“start”, start))
app.add_handler(conv)
app.add_handler(CallbackQueryHandler(cb))
print(“Bot started!”)
app.run_polling()

if **name** == “**main**”:
main()
