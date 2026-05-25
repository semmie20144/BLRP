import discord
import json
from datetime import datetime

def load_config():

    with open("config.json", "r") as f:
        return json.load(f)

async def send_log(
    guild,
    title,
    description,
    color=0xff0000
):

    config = load_config()

    channel = guild.get_channel(
        config["log_channel"]
    )

    if not channel:
        return

    embed = discord.Embed(
        title=title,
        description=description,
        color=color,
        timestamp=datetime.utcnow()
    )

    await channel.send(embed=embed)