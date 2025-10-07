import os
import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes
from core.database import DatabaseManager
from typing import List

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class YupooTelegramBot:
    def __init__(self, token: str, db_manager: DatabaseManager):
        self.application = Application.builder().token(token).build()
        self.db_manager = db_manager
        self._setup_handlers()

    def _setup_handlers(self):
        self.application.add_handler(CommandHandler("start", self.start))
        self.application.add_handler(CommandHandler("brands", self.show_brands))
        self.application.add_handler(CommandHandler("search", self.search_products))
        self.application.add_handler(CallbackQueryHandler(self.button_handler))

    async def start(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        welcome_text = """
        🤖 Yupoo Catalog Bot

        Available commands:
        /brands - Show all brands
        /search - Search products by brand
        """
        await update.message.reply_text(welcome_text)

    async def show_brands(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        brands = self.db_manager.get_all_brands()

        if not brands:
            await update.message.reply_text("No brands found in database.")
            return

        keyboard = []
        for brand in brands[:10]:
            keyboard.append([InlineKeyboardButton(brand, callback_data=f"brand_{brand}")])

        reply_markup = InlineKeyboardMarkup(keyboard)
        await update.message.reply_text(
            "Select a brand:",
            reply_markup=reply_markup
        )

    async def search_products(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        if not context.args:
            await update.message.reply_text("Usage: /search <brand_name>")
            return

        brand = ' '.join(context.args)
        products = self.db_manager.get_products_by_brand(brand, limit=5)

        if not products:
            await update.message.reply_text(f"No products found for brand: {brand}")
            return

        response = f"📦 Products for {brand}:\n\n"
        for product in products:
            response += f"🏷 {product.name}\n"
            response += f"📁 Category: {product.category}\n"
            response += f"🛒 Seller: {product.seller_name}\n"
            response += f"⭐ Confidence: {product.confidence:.2f}\n"
            response += f"🔗 {product.source_url}\n\n"

        await update.message.reply_text(response)

    async def button_handler(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        query = update.callback_query
        await query.answer()

        if query.data.startswith('brand_'):
            brand = query.data.replace('brand_', '')
            products = self.db_manager.get_products_by_brand(brand, limit=3)

            if products:
                response = f"Top products for {brand}:\n\n"
                for product in products:
                    response += f"• {product.name}\n"
                await query.edit_message_text(response)
            else:
                await query.edit_message_text(f"No products found for {brand}")

    def run(self):
        logger.info("Starting Telegram bot...")
        self.application.run_polling()