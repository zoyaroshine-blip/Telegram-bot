#!/usr/bin/env python3
# ======================================================
# 📂 FILE BOT - COMPLETE WITH PRIVATE CHANNEL SUPPORT
# ======================================================
# 
# 📦 Install: pip install python-telegram-bot
# 🚀 Run: python mybot.py
#
# ======================================================

import json
import os
import logging
from datetime import datetime
from typing import List, Dict, Optional

from telegram import (
    Update,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    BotCommand
)
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    CallbackQueryHandler,
    ContextTypes,
    MessageHandler,
    filters
)
from telegram.constants import ParseMode

# ======================================================
# 📝 CONFIGURATION
# ======================================================

BOT_TOKEN = "8606175656:AAGYVWmbm24dY7CKIquaJm0esFupHMwb4q0"  # Your token
ADMIN_ID = 6258296048  # Your admin ID

# ======================================================
# 📢 CHANNEL CONFIGURATION (All Private Channels)
# ======================================================

CHANNELS = [
    {
        "name": "📢 JOIN MAIN CHANNEL",
        "chat_id": "-1003019675955",
        "invite_link": "https://t.me/+Iu50-OKDWJgwN2M1"
    },
    {
        "name": "🎯 SECOND CHANNEL",
        "chat_id": "-1002440767379",
        "invite_link": "https://t.me/+gJYmWk7Cs7QxMjg1"
    },
    {
        "name": "💬 PRIVATE GROUP",
        "chat_id": "-1003999522198",
        "invite_link": "https://t.me/+w9fwsGTJ50dlMGY1"
    }
]

# ======================================================
# ⚙️ SETUP
# ======================================================

logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

DB_FILE = "files.json"
STATS_FILE = "stats.json"

# ======================================================
# 📁 DATABASE
# ======================================================

class Database:
    @staticmethod
    def load_files() -> List[Dict]:
        if not os.path.exists(DB_FILE):
            with open(DB_FILE, "w") as f:
                json.dump([], f)
        try:
            with open(DB_FILE, "r") as f:
                return json.load(f)
        except:
            return []
    
    @staticmethod
    def save_files(data: List[Dict]):
        with open(DB_FILE, "w") as f:
            json.dump(data, f, indent=4)
    
    @staticmethod
    def load_stats() -> Dict:
        if not os.path.exists(STATS_FILE):
            with open(STATS_FILE, "w") as f:
                json.dump({"users": 0, "verified": 0}, f)
        try:
            with open(STATS_FILE, "r") as f:
                return json.load(f)
        except:
            return {"users": 0, "verified": 0}
    
    @staticmethod
    def save_stats(data: Dict):
        with open(STATS_FILE, "w") as f:
            json.dump(data, f, indent=4)

# ======================================================
# 🎨 UI DESIGN
# ======================================================

class UI:
    @staticmethod
    def welcome(user_name: str) -> str:
        return f"""
╔══════════════════════════════════════╗
║     📂 FILE SHARING BOT             ║
║     Powered by @Skgamer04            ║
╚══════════════════════════════════════╝

👋 **Welcome {user_name}!**

📌 **To access all files, join our channels:**

✅ **Why Join?**
• Exclusive Content
• Latest Updates
• Premium Files
• Community Support

═══════════════════════════════════════

🔽 **Click buttons below to join all channels!**
"""
    
    @staticmethod
    def verified() -> str:
        return """
╔══════════════════════════════════════╗
║     ✅ VERIFICATION SUCCESSFUL      ║
╚══════════════════════════════════════╝

🎉 **Congratulations! You're verified!**

📂 **All files are now available to you.**

═══════════════════════════════════════
📌 Click any file below to download!
"""
    
    @staticmethod
    def file_list(files: List[Dict]) -> str:
        if not files:
            return """
╔══════════════════════════════════════╗
║     📂 NO FILES AVAILABLE           ║
╚══════════════════════════════════════╝

📌 No files have been added yet.

💡 Please check back later!
"""
        
        text = """
╔══════════════════════════════════════╗
║     📂 AVAILABLE FILES              ║
╚══════════════════════════════════════╝

"""
        for i, item in enumerate(files, 1):
            text += f"📄 **{i}.** {item['text']}\n"
            text += f"🔗 [Click to Download]({item['link']})\n"
            if 'added' in item:
                text += f"📅 Added: {item['added']}\n"
            text += "─" * 30 + "\n"
        
        text += """
═══════════════════════════════════════
📌 Click on any file to download!
"""
        return text

# ======================================================
# 🔒 PRIVATE CHANNEL CHECKER
# ======================================================

async def check_joined(bot, user_id: int) -> bool:
    """Check if user has joined all channels (supports private channels)"""
    for channel in CHANNELS:
        try:
            # Get chat_id (works for both public and private)
            chat_id = channel.get("chat_id")
            
            # If no chat_id, try username
            if not chat_id:
                chat_id = channel.get("username")
                if chat_id and not chat_id.startswith("@"):
                    chat_id = "@" + chat_id
            
            # Convert to int if it's a chat_id
            if isinstance(chat_id, str) and chat_id.startswith("-"):
                chat_id = int(chat_id)
            
            # Get member status
            member = await bot.get_chat_member(chat_id, user_id)
            
            if member.status in ["left", "kicked"]:
                logger.info(f"User {user_id} not in {channel['name']}")
                return False
                
            logger.info(f"User {user_id} is in {channel['name']}")
            
        except Exception as e:
            logger.warning(f"Check failed for {channel['name']}: {e}")
            return False
    
    return True

# ======================================================
# 🔗 KEYBOARD GENERATORS
# ======================================================

def get_join_keyboard():
    """Create join buttons with private channel support"""
    buttons = []
    
    for channel in CHANNELS:
        # Use invite link if available (for private channels)
        if "invite_link" in channel:
            link = channel["invite_link"]
        elif "username" in channel:
            link = f"https://t.me/{channel['username'].replace('@','')}"
        else:
            # Fallback: use chat_id
            chat_id = str(channel.get("chat_id", ""))
            if chat_id.startswith("-100"):
                link = f"https://t.me/c/{chat_id[4:]}"
            else:
                link = f"https://t.me/joinchat/{chat_id}"
        
        buttons.append([
            InlineKeyboardButton(f"🔗 {channel['name']}", url=link)
        ])
    
    buttons.append([
        InlineKeyboardButton("✅ CHECK JOIN STATUS", callback_data="check_join")
    ])
    
    return InlineKeyboardMarkup(buttons)

def get_file_keyboard(files: List[Dict]):
    """Create file download buttons"""
    buttons = []
    for item in files:
        buttons.append([
            InlineKeyboardButton(f"📄 {item['text']}", url=item['link'])
        ])
    buttons.append([
        InlineKeyboardButton("🔄 REFRESH FILES", callback_data="refresh")
    ])
    return InlineKeyboardMarkup(buttons)

# ======================================================
# 🤖 COMMAND HANDLERS
# ======================================================

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /start command"""
    user = update.effective_user
    
    # Update stats
    stats = Database.load_stats()
    stats["users"] = stats.get("users", 0) + 1
    Database.save_stats(stats)
    
    joined = await check_joined(context.bot, user.id)
    
    if not joined:
        await update.message.reply_text(
            UI.welcome(user.first_name),
            reply_markup=get_join_keyboard(),
            parse_mode=ParseMode.MARKDOWN
        )
        return
    
    await update.message.reply_text(UI.verified(), parse_mode=ParseMode.MARKDOWN)
    await show_files(update, context)

async def show_files(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Show all available files"""
    files = Database.load_files()
    text = UI.file_list(files)
    keyboard = get_file_keyboard(files)
    
    if update.callback_query:
        await update.callback_query.message.reply_text(
            text,
            reply_markup=keyboard,
            parse_mode=ParseMode.MARKDOWN,
            disable_web_page_preview=True
        )
    else:
        await update.message.reply_text(
            text,
            reply_markup=keyboard,
            parse_mode=ParseMode.MARKDOWN,
            disable_web_page_preview=True
        )

async def check_button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle check join button"""
    query = update.callback_query
    user = query.from_user
    await query.answer()
    
    joined = await check_joined(context.bot, user.id)
    
    if not joined:
        await query.answer(
            "❌ Please join ALL channels first!",
            show_alert=True
        )
        return
    
    # Update verified stats
    stats = Database.load_stats()
    stats["verified"] = stats.get("verified", 0) + 1
    Database.save_stats(stats)
    
    await query.message.reply_text(UI.verified(), parse_mode=ParseMode.MARKDOWN)
    await show_files(update, context)

async def refresh_button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle refresh button"""
    query = update.callback_query
    await query.answer("🔄 Refreshing files...")
    await show_files(update, context)

# ======================================================
# 👑 ADMIN COMMANDS
# ======================================================

async def add_file(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Add new file"""
    if update.effective_user.id != ADMIN_ID:
        await update.message.reply_text("⛔ **Unauthorized Access!**", parse_mode=ParseMode.MARKDOWN)
        return
    
    try:
        msg = update.message.text.replace("/add ", "")
        text, link = msg.split("|")
        text = text.strip()
        link = link.strip()
        
        if not text or not link:
            raise ValueError("Empty fields")
        
        if not link.startswith(("http://", "https://")):
            link = "https://" + link
        
        data = Database.load_files()
        
        # Check duplicate
        for item in data:
            if item["text"].lower() == text.lower():
                await update.message.reply_text(
                    f"⚠️ **Duplicate File!**\n\nFile '{text}' already exists.",
                    parse_mode=ParseMode.MARKDOWN
                )
                return
        
        data.append({
            "text": text, 
            "link": link, 
            "added": datetime.now().strftime("%Y-%m-%d %H:%M")
        })
        Database.save_files(data)
        
        await update.message.reply_text(
            f"✅ **File Added Successfully!**\n\n"
            f"📄 **Name:** {text}\n"
            f"🔗 **Link:** {link}\n"
            f"📅 **Added:** {datetime.now().strftime('%Y-%m-%d %H:%M')}\n\n"
            f"📂 **Total Files:** {len(data)}",
            parse_mode=ParseMode.MARKDOWN
        )
    except:
        await update.message.reply_text(
            "❌ **Invalid Format!**\n\n"
            "📝 **Usage:**\n"
            "`/add Button Name | Link`\n\n"
            "📌 **Example:**\n"
            "`/add GTA V | https://example.com/gta5`",
            parse_mode=ParseMode.MARKDOWN
        )

async def list_files(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """List all files for admin"""
    if update.effective_user.id != ADMIN_ID:
        await update.message.reply_text("⛔ **Unauthorized Access!**", parse_mode=ParseMode.MARKDOWN)
        return
    
    files = Database.load_files()
    if not files:
        await update.message.reply_text("📂 **No files found in database.**", parse_mode=ParseMode.MARKDOWN)
        return
    
    text = "📂 **FILE LIST**\n" + "═" * 30 + "\n\n"
    for i, item in enumerate(files, 1):
        text += f"**{i}.** {item['text']}\n"
        text += f"🔗 {item['link']}\n"
        if 'added' in item:
            text += f"📅 {item['added']}\n"
        text += "─" * 30 + "\n"
    
    await update.message.reply_text(text, parse_mode=ParseMode.MARKDOWN, disable_web_page_preview=True)

async def delete_file(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Delete a file"""
    if update.effective_user.id != ADMIN_ID:
        await update.message.reply_text("⛔ **Unauthorized Access!**", parse_mode=ParseMode.MARKDOWN)
        return
    
    try:
        if not context.args:
            await update.message.reply_text(
                "❌ **Missing file number!**\n\n"
                "📝 **Usage:** `/delete number`\n"
                "📌 **Example:** `/delete 1`\n\n"
                "Use `/files` to see all files.",
                parse_mode=ParseMode.MARKDOWN
            )
            return
        
        index = int(context.args[0]) - 1
        data = Database.load_files()
        
        if index < 0 or index >= len(data):
            await update.message.reply_text(
                f"❌ **Invalid file number!**\n\n"
                f"📊 **Total files:** {len(data)}\n"
                f"📌 Use `/files` to see the list.",
                parse_mode=ParseMode.MARKDOWN
            )
            return
        
        removed = data.pop(index)
        Database.save_files(data)
        
        await update.message.reply_text(
            f"🗑️ **File Deleted Successfully!**\n\n"
            f"📄 **Name:** {removed['text']}\n"
            f"🔗 **Link:** {removed['link']}\n\n"
            f"📂 **Remaining Files:** {len(data)}",
            parse_mode=ParseMode.MARKDOWN
        )
    except ValueError:
        await update.message.reply_text(
            "❌ **Invalid number!**\n\n"
            "📝 **Usage:** `/delete number`\n"
            "📌 **Example:** `/delete 1`",
            parse_mode=ParseMode.MARKDOWN
        )

async def stats(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """View bot statistics"""
    if update.effective_user.id != ADMIN_ID:
        await update.message.reply_text("⛔ **Unauthorized Access!**", parse_mode=ParseMode.MARKDOWN)
        return
    
    stats = Database.load_stats()
    files = Database.load_files()
    
    text = f"""
╔══════════════════════════════════════╗
║     📊 BOT STATISTICS              ║
╚══════════════════════════════════════╝

👥 **Total Users:** {stats.get('users', 0)}
✅ **Verified Users:** {stats.get('verified', 0)}
📂 **Total Files:** {len(files)}
📅 **Updated:** {datetime.now().strftime('%Y-%m-%d %H:%M')}

═══════════════════════════════════════
🟢 **Bot Status:** Active
🤖 **Powered by:** @SGCheats
"""
    await update.message.reply_text(text, parse_mode=ParseMode.MARKDOWN)

async def admin(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Show admin panel"""
    if update.effective_user.id != ADMIN_ID:
        await update.message.reply_text("⛔ **Unauthorized Access!**", parse_mode=ParseMode.MARKDOWN)
        return
    
    text = f"""
╔══════════════════════════════════════╗
║     👑 ADMIN CONTROL PANEL          ║
╚══════════════════════════════════════╝

📋 **Available Commands:**

➕ `/add Button | Link`
   ➜ Add new file

📂 `/files`
   ➜ View all files

🗑 `/delete number`
   ➜ Delete a file

📊 `/stats`
   ➜ View statistics

🔄 `/reset`
   ➜ Reset database

═══════════════════════════════════════
📌 **Example:**
`/add GTA V | https://example.com`

👑 **Admin ID:** `{ADMIN_ID}`
"""
    await update.message.reply_text(text, parse_mode=ParseMode.MARKDOWN)

async def reset(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Reset database"""
    if update.effective_user.id != ADMIN_ID:
        await update.message.reply_text("⛔ **Unauthorized Access!**", parse_mode=ParseMode.MARKDOWN)
        return
    
    # Create backup before reset
    files = Database.load_files()
    if files:
        backup_file = f"backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(backup_file, "w") as f:
            json.dump(files, f, indent=4)
        
        Database.save_files([])
        
        await update.message.reply_text(
            f"🔄 **Database Reset Successfully!**\n\n"
            f"📦 **Backup saved:** `{backup_file}`\n"
            f"🗑️ **Files removed:** {len(files)}\n"
            f"📂 **Database is now empty.**",
            parse_mode=ParseMode.MARKDOWN
        )
    else:
        await update.message.reply_text(
            "📂 **Database is already empty!**",
            parse_mode=ParseMode.MARKDOWN
        )

async def unknown(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle unknown commands"""
    await update.message.reply_text(
        "❓ **Unknown Command!**\n\n"
        "📌 **Available Commands:**\n"
        "`/start` - 🚀 Start the bot\n"
        "`/admin` - 👑 Admin panel\n\n"
        "Type `/admin` to see all admin commands.",
        parse_mode=ParseMode.MARKDOWN
    )

# ======================================================
# 🚀 MAIN APPLICATION
# ======================================================

def main():
    """Start the bot"""
    try:
        app = ApplicationBuilder().token(BOT_TOKEN).build()
        
        # Add command handlers
        app.add_handler(CommandHandler("start", start))
        app.add_handler(CommandHandler("add", add_file))
        app.add_handler(CommandHandler("files", list_files))
        app.add_handler(CommandHandler("delete", delete_file))
        app.add_handler(CommandHandler("stats", stats))
        app.add_handler(CommandHandler("admin", admin))
        app.add_handler(CommandHandler("reset", reset))
        
        # Add callback handlers
        app.add_handler(CallbackQueryHandler(check_button, pattern="check_join"))
        app.add_handler(CallbackQueryHandler(refresh_button, pattern="refresh"))
        
        # Add unknown command handler
        app.add_handler(MessageHandler(filters.COMMAND, unknown))
        
        # Set bot commands
        app.bot.set_my_commands([
            BotCommand("start", "🚀 Start the bot"),
            BotCommand("admin", "👑 Admin panel"),
        ])
        
        print("\n" + "=" * 50)
        print("🤖 BOT STARTED SUCCESSFULLY!")
        print("=" * 50)
        print(f"👑 Admin ID: {ADMIN_ID}")
        print(f"📂 Files: {len(Database.load_files())}")
        print(f"📢 Channels: {len(CHANNELS)}")
        print("=" * 50)
        print("\n✅ Bot is running... Press Ctrl+C to stop.")
        print("=" * 50 + "\n")
        
        app.run_polling()
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        print("\n📌 Check your token and internet connection.")
        print("📌 Make sure the bot is added to all private channels.")

if __name__ == "__main__":
    main())
    await show_files(update, context)

# ======================================================
# 👑 ADMIN COMMANDS
# ======================================================

async def add_file(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Add new file"""
    if update.effective_user.id != ADMIN_ID:
        await update.message.reply_text("⛔ **Unauthorized Access!**", parse_mode=ParseMode.MARKDOWN)
        return
    
    try:
        msg = update.message.text.replace("/add ", "")
        text, link = msg.split("|")
        text = text.strip()
        link = link.strip()
        
        if not text or not link:
            raise ValueError("Empty fields")
        
        if not link.startswith(("http://", "https://")):
            link = "https://" + link
        
        data = Database.load_files()
        
        # Check duplicate
        for item in data:
            if item["text"].lower() == text.lower():
                await update.message.reply_text(
                    f"⚠️ **Duplicate File!**\n\nFile '{text}' already exists.",
                    parse_mode=ParseMode.MARKDOWN
                )
                return
        
        data.append({
            "text": text, 
            "link": link, 
            "added": datetime.now().strftime("%Y-%m-%d %H:%M")
        })
        Database.save_files(data)
        
        await update.message.reply_text(
            f"✅ **File Added Successfully!**\n\n"
            f"📄 **Name:** {text}\n"
            f"🔗 **Link:** {link}\n"
            f"📅 **Added:** {datetime.now().strftime('%Y-%m-%d %H:%M')}\n\n"
            f"📂 **Total Files:** {len(data)}",
            parse_mode=ParseMode.MARKDOWN
        )
    except:
        await update.message.reply_text(
            "❌ **Invalid Format!**\n\n"
            "📝 **Usage:**\n"
            "`/add Button Name | Link`\n\n"
            "📌 **Example:**\n"
            "`/add GTA V | https://example.com/gta5`",
            parse_mode=ParseMode.MARKDOWN
        )

async def list_files(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """List all files for admin"""
    if update.effective_user.id != ADMIN_ID:
        await update.message.reply_text("⛔ **Unauthorized Access!**", parse_mode=ParseMode.MARKDOWN)
        return
    
    files = Database.load_files()
    if not files:
        await update.message.reply_text("📂 **No files found in database.**", parse_mode=ParseMode.MARKDOWN)
        return
    
    text = "📂 **FILE LIST**\n" + "═" * 30 + "\n\n"
    for i, item in enumerate(files, 1):
        text += f"**{i}.** {item['text']}\n"
        text += f"🔗 {item['link']}\n"
        if 'added' in item:
            text += f"📅 {item['added']}\n"
        text += "─" * 30 + "\n"
    
    await update.message.reply_text(text, parse_mode=ParseMode.MARKDOWN, disable_web_page_preview=True)

async def delete_file(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Delete a file"""
    if update.effective_user.id != ADMIN_ID:
        await update.message.reply_text("⛔ **Unauthorized Access!**", parse_mode=ParseMode.MARKDOWN)
        return
    
    try:
        if not context.args:
            await update.message.reply_text(
                "❌ **Missing file number!**\n\n"
                "📝 **Usage:** `/delete number`\n"
                "📌 **Example:** `/delete 1`\n\n"
                "Use `/files` to see all files.",
                parse_mode=ParseMode.MARKDOWN
            )
            return
        
        index = int(context.args[0]) - 1
        data = Database.load_files()
        
        if index < 0 or index >= len(data):
            await update.message.reply_text(
                f"❌ **Invalid file number!**\n\n"
                f"📊 **Total files:** {len(data)}\n"
                f"📌 Use `/files` to see the list.",
                parse_mode=ParseMode.MARKDOWN
            )
            return
        
        removed = data.pop(index)
        Database.save_files(data)
        
        await update.message.reply_text(
            f"🗑️ **File Deleted Successfully!**\n\n"
            f"📄 **Name:** {removed['text']}\n"
            f"🔗 **Link:** {removed['link']}\n\n"
            f"📂 **Remaining Files:** {len(data)}",
            parse_mode=ParseMode.MARKDOWN
        )
    except ValueError:
        await update.message.reply_text(
            "❌ **Invalid number!**\n\n"
            "📝 **Usage:** `/delete number`\n"
            "📌 **Example:** `/delete 1`",
            parse_mode=ParseMode.MARKDOWN
        )

async def stats(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """View bot statistics"""
    if update.effective_user.id != ADMIN_ID:
        await update.message.reply_text("⛔ **Unauthorized Access!**", parse_mode=ParseMode.MARKDOWN)
        return
    
    stats = Database.load_stats()
    files = Database.load_files()
    
    text = f"""
╔══════════════════════════════════════╗
║     📊 BOT STATISTICS              ║
╚══════════════════════════════════════╝

👥 **Total Users:** {stats.get('users', 0)}
✅ **Verified Users:** {stats.get('verified', 0)}
📂 **Total Files:** {len(files)}
📅 **Updated:** {datetime.now().strftime('%Y-%m-%d %H:%M')}

═══════════════════════════════════════
🟢 **Bot Status:** Active
🤖 **Powered by:** @SGCheats
"""
    await update.message.reply_text(text, parse_mode=ParseMode.MARKDOWN)

async def admin(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Show admin panel"""
    if update.effective_user.id != ADMIN_ID:
        await update.message.reply_text("⛔ **Unauthorized Access!**", parse_mode=ParseMode.MARKDOWN)
        return
    
    text = f"""
╔══════════════════════════════════════╗
║     👑 ADMIN CONTROL PANEL          ║
╚══════════════════════════════════════╝

📋 **Available Commands:**

➕ `/add Button | Link`
   ➜ Add new file

📂 `/files`
   ➜ View all files

🗑 `/delete number`
   ➜ Delete a file

📊 `/stats`
   ➜ View statistics

🔄 `/reset`
   ➜ Reset database

═══════════════════════════════════════
📌 **Example:**
`/add GTA V | https://example.com`

👑 **Admin ID:** `{ADMIN_ID}`
"""
    await update.message.reply_text(text, parse_mode=ParseMode.MARKDOWN)

async def reset(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Reset database"""
    if update.effective_user.id != ADMIN_ID:
        await update.message.reply_text("⛔ **Unauthorized Access!**", parse_mode=ParseMode.MARKDOWN)
        return
    
    # Create backup before reset
    files = Database.load_files()
    if files:
        backup_file = f"backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(backup_file, "w") as f:
            json.dump(files, f, indent=4)
        
        Database.save_files([])
        
        await update.message.reply_text(
            f"🔄 **Database Reset Successfully!**\n\n"
            f"📦 **Backup saved:** `{backup_file}`\n"
            f"🗑️ **Files removed:** {len(files)}\n"
            f"📂 **Database is now empty.**",
            parse_mode=ParseMode.MARKDOWN
        )
    else:
        await update.message.reply_text(
            "📂 **Database is already empty!**",
            parse_mode=ParseMode.MARKDOWN
        )

async def unknown(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle unknown commands"""
    await update.message.reply_text(
        "❓ **Unknown Command!**\n\n"
        "📌 **Available Commands:**\n"
        "`/start` - 🚀 Start the bot\n"
        "`/admin` - 👑 Admin panel\n\n"
        "Type `/admin` to see all admin commands.",
        parse_mode=ParseMode.MARKDOWN
    )

# ======================================================
# 🚀 MAIN APPLICATION
# ======================================================

def main():
    """Start the bot"""
    try:
        app = ApplicationBuilder().token(BOT_TOKEN).build()
        
        # Add command handlers
        app.add_handler(CommandHandler("start", start))
        app.add_handler(CommandHandler("add", add_file))
        app.add_handler(CommandHandler("files", list_files))
        app.add_handler(CommandHandler("delete", delete_file))
        app.add_handler(CommandHandler("stats", stats))
        app.add_handler(CommandHandler("admin", admin))
        app.add_handler(CommandHandler("reset", reset))
        
        # Add callback handlers
        app.add_handler(CallbackQueryHandler(check_button, pattern="check_join"))
        app.add_handler(CallbackQueryHandler(refresh_button, pattern="refresh"))
        
        # Add unknown command handler
        app.add_handler(MessageHandler(filters.COMMAND, unknown))
        
        # Set bot commands
        app.bot.set_my_commands([
            BotCommand("start", "🚀 Start the bot"),
            BotCommand("admin", "👑 Admin panel"),
        ])
        
        print("\n" + "=" * 50)
        print("🤖 BOT STARTED SUCCESSFULLY!")
        print("=" * 50)
        print(f"👑 Admin ID: {ADMIN_ID}")
        print(f"📂 Files: {len(Database.load_files())}")
        print(f"📢 Channels: {len(CHANNELS)}")
        print("=" * 50)
        print("\n✅ Bot is running... Press Ctrl+C to stop.")
        print("=" * 50 + "\n")
        
        app.run_polling()
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        print("\n📌 Check your token and internet connection.")
        print("📌 Make sure the bot is added to all private channels.")

if __name__ == "__main__":
    main()
