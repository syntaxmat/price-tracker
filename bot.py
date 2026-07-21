import discord
from discord.ext import commands
import json
import os
from dotenv import load_dotenv

# Initialize the bot with a command prefix (e.g., !add)
intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix="!", intents=intents)

# Find the exact path to parts.json in your project directory
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# 2. Calculate the absolute path to your hidden .env file
ENV_PATH = os.path.join(BASE_DIR, ".env")

# 3. Force load_dotenv to read the safe file directly
load_dotenv(dotenv_path=ENV_PATH)

# 4. Extract the bot token securely from memory
BOT_TOKEN = os.getenv("DISCORD_BOT_TOKEN")

JSON_PATH = os.path.join(BASE_DIR, "parts.json")

def save_to_json(part_name, url, target_price):
    # 1. Load existing data
    if os.path.exists(JSON_PATH):
        with open(JSON_PATH, "r", encoding="utf-8") as f:
            try:
                data = json.load(f)
            except json.JSONDecodeError:
                data = {}
    else:
        data = {}

    # 2. Append the new hardware item
    data[part_name] = {
        "url": url,
        "target_price": int(target_price)
    }

    # 3. Write back to the file with perfect JSON indentation
    with open(JSON_PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)

def remove_from_json(part_name):
    #Load data
    if os.path.exists(JSON_PATH):
        with open(JSON_PATH, "r", encoding="utf-8") as f:
                data = json.load(f)

    # Remove item
        del data[part_name]
        with open(JSON_PATH, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)


def show_json():
    if os.path.exists(JSON_PATH):
        with open(JSON_PATH, "r", encoding="utf-8") as f:
            try:
                data = json.load(f)
            except json.JSONDecodeError:
                return "⚠️ Tracking file is corrupted or empty."

        if not data:
            return "⚠️ Your tracking list is currently empty."

        # FIXED: Build a complete list string instead of returning on the first loop
        lines = ["📋 **Currently Tracked Parts:**\n"]
        for key, details in data.items():
            lines.append(
                f"🔹 **{key}**\n   • **URL:** {details['url']}\n   • **Target Price:** ${details['target_price']}\n")

        return "\n".join(lines)

    return "⚠️ Tracking file does not exist yet. Add an item using `!add`."

@bot.event
async def on_ready():
    print(f"🤖 Bot is online as {bot.user.name}!")

@bot.command(name="add")
async def add_part(ctx, part_name: str, url: str, target_price : float, website : str):
    """Command syntax: !add "Item Name" URL Price"""
    try:
        save_to_json(part_name, url, target_price, website)
        await ctx.send(f"✅ Successfully added **{part_name}** to your tracking list! Target: ${target_price}")
    except Exception as e:
        await ctx.send(f"❌ Error adding item: {e} - Make sure the !add syntax looks like this: !add part_name url target_price website")

@bot.command(name="remove")
async def remove_part(ctx, *, part_name: str):
    """Command syntax: !remove "Item Name" """
    try:
        remove_from_json(part_name)
        await ctx.send(f"✅ Successfully removed **{part_name}** from your tracking list!")
    except Exception as e:
        await ctx.send(f"❌ Error removing item: {e} - Make sure the !add syntax looks like this: !remove part_name")

@bot.command(name="list")
async def show_list(ctx):
    try:
        await ctx.send(show_json())
    except Exception as e:
        await ctx.send(f"❌ Error listing items: {e}")

# 5. Debug Safety Check: Catch a None value BEFORE running the bot
if BOT_TOKEN is None:
    print("⚠️ CRITICAL WARNING: DISCORD_BOT_TOKEN is returning None inside bot.py!")
    print(f"Please check that 'DISCORD_BOT_TOKEN=' is spelled correctly inside: {ENV_PATH}")
else:
    # 6. Run the bot engine safely using the loaded token variable
    bot.run(BOT_TOKEN)
