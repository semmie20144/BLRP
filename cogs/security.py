import discord
from discord.ext import commands
from discord import app_commands
import json
from utils import send_log

OWNER_ID = 1094877411042132089

class Security(commands.Cog):

    def __init__(self, bot):
        self.bot = bot

    def config(self):
        with open("config.json", "r") as f:
            return json.load(f)

    def save(self, data):
        with open("config.json", "w") as f:
            json.dump(data, f, indent=4)

    @app_commands.command(name="security")
    async def security(self, interaction: discord.Interaction):

        if interaction.user.id != OWNER_ID:
            return await interaction.response.send_message("No access", ephemeral=True)

        config = self.config()

        text = "\n".join(
            f"{'🟢' if v else '🔴'} {k}"
            for k, v in config["modules"].items()
        )

        view = SecurityView(self)

        embed = discord.Embed(
            title="🛡 Security Panel",
            description=text,
            color=0x2b2d31
        )

        await interaction.response.send_message(embed=embed, view=view)

class SecurityView(discord.ui.View):

    def __init__(self, cog):
        super().__init__()
        self.cog = cog

    @discord.ui.select(
        placeholder="Select module",
        options=[
            discord.SelectOption(label="Anti Bot Add", value="anti_bot_add"),
            discord.SelectOption(label="Dangerous Permissions", value="dangerous_permissions"),
            discord.SelectOption(label="Anti Ban Abuse", value="anti_ban_abuse"),
        ]
    )
    async def select(self, interaction: discord.Interaction, select: discord.ui.Select):

        self.cog.selected = select.values[0]

        await interaction.response.send_message(
            f"Selected: {self.cog.selected}",
            ephemeral=True
        )

    @discord.ui.button(label="Toggle", style=discord.ButtonStyle.green)
    async def toggle(self, interaction: discord.Interaction, button: discord.ui.Button):

        if interaction.user.id != OWNER_ID:
            return

        config = self.cog.config()

        module = getattr(self.cog, "selected", None)

        if not module:
            return await interaction.response.send_message("Select module first", ephemeral=True)

        config["modules"][module] = not config["modules"][module]

        self.cog.save(config)

        await send_log(
            interaction.guild,
            "🛡 Security Updated",
            f"{module} = {config['modules'][module]}"
        )

        await interaction.response.send_message("Updated", ephemeral=True)

async def setup(bot):
    await bot.add_cog(Security(bot))