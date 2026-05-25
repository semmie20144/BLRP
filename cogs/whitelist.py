import discord
from discord.ext import commands
from discord import app_commands
from utils import send_log

WHITELIST = {}

MODULES = ["anti_bot_add", "dangerous_permissions", "anti_ban_abuse"]
TIMES = ["1m","30m","1h","2h","5h","1d","1w","perm"]

class Whitelist(commands.Cog):

    def __init__(self, bot):
        self.bot = bot

    @app_commands.command(name="whitelist")
    async def whitelist(self, interaction, user: discord.Member, reason: str):

        if not hasattr(self, "data"):
            self.data = {}

        view = WhitelistView()

        self.data["user"] = user
        self.data["reason"] = reason

        await interaction.response.send_message(
            "Select module + time:",
            view=view,
            ephemeral=True
        )

class WhitelistView(discord.ui.View):

    module = None
    time = None

    @discord.ui.select(
        placeholder="Module",
        options=[discord.SelectOption(label=m, value=m) for m in MODULES]
    )
    async def module_select(self, interaction, select):

        self.module = select.values[0]
        await interaction.response.send_message(f"Module: {self.module}", ephemeral=True)

    @discord.ui.select(
        placeholder="Time",
        options=[discord.SelectOption(label=t, value=t) for t in TIMES]
    )
    async def time_select(self, interaction, select):

        self.time = select.values[0]
        await interaction.response.send_message(f"Time: {self.time}", ephemeral=True)

    @discord.ui.button(label="Confirm", style=discord.ButtonStyle.green)
    async def confirm(self, interaction, button):

        if not self.module or not self.time:
            return await interaction.response.send_message("Select both", ephemeral=True)

        await send_log(
            interaction.guild,
            "✅ Whitelist",
            f"Module: {self.module}\nTime: {self.time}"
        )

        await interaction.response.send_message("Whitelisted", ephemeral=True)

async def setup(bot):
    await bot.add_cog(Whitelist(bot))