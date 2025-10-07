from telegram import Update
from telegram.ext import ContextTypes
from core.database import DatabaseManager


async def stats_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    db_manager = context.bot_data['db_manager']
    brands = db_manager.get_all_brands()
    products_count = len(db_manager.get_products_by_brand(brands[0] if brands else '', limit=1000))

    await update.message.reply_text(
        f"📊 Статистика:\n"
        f"• Брендів: {len(brands)}\n"
        f"• Продуктів: {products_count}\n"
        f"• Використовуйте /brands для перегляду"
    )