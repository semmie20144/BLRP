import discord
from discord.ext import commands
from discord import app_commands
import json
from utils import send_log

class Quarantine(commands.Cog):

    def __init__(self, bot):
        self.bot = bot

    def config(self):

        with open("config.json", "r") as f:
            return json.load(f)

    @app_commands.command(name="quarantine")
    async def quarantine(
        self,
        interaction: discord.Interaction,
        member: discord.Member,
        reason: str = "No reason"
    ):

        config = self.config()

        if interaction.user.id != config["owner_id"]:
            return

        role = interaction.guild.get_role(
            config["quarantine_role"]
        )

        for r in member.roles:
            try:
                await member.remove_roles(r)
            except:
                pass

        await member.add_roles(role)

        await send_log(
            interaction.guild,
            "🛡 User Quarantined",
            (
                f"User: {member.mention}\n"
                f"Reason: {reason}"
            )
        )

        await interaction.response.send_message(
            f"🛡 Quarantined {member.mention}"
        )

    @app_commands.command(name="unquarantine")
    async def unquarantine(
        self,
        interaction: discord.Interaction,
        member: discord.Member
    ):

        config = self.config()

        role = interaction.guild.get_role(
            config["quarantine_role"]
        )

        await member.remove_roles(role)

        await send_log(
            interaction.guild,
            "✅ User Unquarantined",
            f"{member.mention}"
        )

        await interaction.response.send_message(
            f"✅ Unquarantined {member.mention}"
        )

async def setup(bot):
    await bot.add_cog(Quarantine(bot))