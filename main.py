import discord
from discord.ext import commands
from dotenv import load_dotenv
import os
import database

load_dotenv()

TOKEN = os.getenv("TOKEN")

intents = discord.Intents.all()

bot = commands.Bot(
    command_prefix="!",
    intents=intents
)

@bot.event
async def on_ready():

    await bot.load_extension("cogs.security")
    await bot.load_extension("cogs.quarantine")
    await bot.load_extension("cogs.whitelist")
    await bot.load_extension("cogs.events")

    await bot.tree.sync()

    print(f"🛡 Online as {bot.user}")

bot.run(TOKEN)