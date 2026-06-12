import json
import asyncio
import sys
import os
from http.server import BaseHTTPRequestHandler
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, MessageHandler, filters, ContextTypes

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from utils.search import search_telegram

BOT_TOKEN = os.environ.get("BOT_TOKEN")

E = {
    "search": "🔍✨",
    "user": "👤💎",
    "id": "🆔🔥",
    "phone": "📞⚡",
    "success": "✅🎉",
    "error": "❌💔",
    "premium": "👑💎",
    "loading": "⏳🌀",
    "info": "ℹ️💡"
}

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [InlineKeyboardButton(f"{E['user']} Search by Username", callback_data="mode_username")],
        [InlineKeyboardButton(f"{E['id']} Search by User ID", callback_data="mode_userid")],
    ]
    await update.message.reply_text(
        f"{E['premium']} *PREMIUM TELEGRAM DATABASE BOT* {E['premium']}\n\n"
        f"Search any user from 38M+ Telegram database.\n"
        f"Get *User ID, Username, Phone Number, Full Name* instantly.\n\n"
        f"👇 *Select search type:*",
        parse_mode='Markdown',
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

async def button_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    
    if query.data == "mode_username":
        context.user_data['search_mode'] = 'username'
        await query.message.reply_text(
            f"{E['search']} Send the *username* (without @)\n\nExample: `Prokyrator24`",
            parse_mode='Markdown'
        )
    elif query.data == "mode_userid":
        context.user_data['search_mode'] = 'user_id'
        await query.message.reply_text(
            f"{E['search']} Send the *User ID*\n\nExample: `1686533205`",
            parse_mode='Markdown'
        )
    await query.message.delete()

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query_text = update.message.text.strip()
    search_mode = context.user_data.get('search_mode')
    
    if not search_mode:
        await update.message.reply_text(f"{E['error']} Please use /start first.")
        return
    
    await update.message.reply_text(f"{E['loading']} Searching `{query_text}`...")
    result = await search_telegram(query_text, search_mode)
    
    if result.get("count", 0) == 0:
        await update.message.reply_text(
            f"{E['error']} No results for `{query_text}`\n\nTry again with /start",
            parse_mode='Markdown'
        )
        return
    
    text = f"{E['premium']} *PREMIUM SEARCH RESULT* {E['premium']}\n\n"
    for idx, rec in enumerate(result.get("results", [])[:5], 1):
        text += f"*📌 Result #{idx}*\n"
        if rec.get("user_id"):
            text += f"{E['id']} *User ID:* `{rec['user_id']}`\n"
        if rec.get("username"):
            text += f"{E['user']} *Username:* @{rec['username']}\n"
        if rec.get("first_name"):
            text += f"👤 *First Name:* {rec['first_name']}\n"
        if rec.get("last_name"):
            text += f"📝 *Last Name:* {rec['last_name']}\n"
        if rec.get("phone"):
            text += f"{E['phone']} *Phone:* `{rec['phone']}`\n"
        text += "─" * 25 + "\n"
    
    text += f"\n{E['success']} *Developer:* Gopal Parmar"
    await update.message.reply_text(text, parse_mode='Markdown')
    context.user_data['search_mode'] = None

class handler(BaseHTTPRequestHandler):
    def do_POST(self):
        length = int(self.headers.get('Content-Length', 0))
        body = self.rfile.read(length)
        
        async def process():
            app = Application.builder().token(BOT_TOKEN).build()
            app.add_handler(CommandHandler("start", start))
            app.add_handler(CallbackQueryHandler(button_callback))
            app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
            update = Update.de_json(json.loads(body), app.bot)
            await app.process_update(update)
        
        asyncio.run(process())
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b'{"ok":true}')
    
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"Premium Bot is running")
