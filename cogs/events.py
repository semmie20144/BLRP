import discord
from discord.ext import commands
import json
from utils import send_log

class Events(commands.Cog):

    def __init__(self, bot):
        self.bot = bot

    # ================= CONFIG =================

    def config(self):
        with open("config.json", "r") as f:
            return json.load(f)

    def owners(self):
        return [
            1428459178371973291,
            1094877411042132089
        ]

    # ================= CHECK OWNER =================

    def is_owner(self, user_id):
        return user_id in self.owners()

    # ================= QUARANTINE =================

    async def quarantine(self, guild, member, reason):

        if self.is_owner(member.id):
            return  # OWNER = NEVER QUARANTINE

        config = self.config()

        role = guild.get_role(config["quarantine_role"])

        if not role:
            return

        try:
            roles_to_remove = [
                r for r in member.roles
                if r != guild.default_role and r != role
            ]

            if roles_to_remove:
                await member.remove_roles(*roles_to_remove)

        except:
            pass

        try:
            await member.add_roles(role)
        except:
            pass

        await send_log(
            guild,
            "🛡 Quarantine",
            f"{member} → {reason}"
        )

    # ================= BOT ADD =================

    @commands.Cog.listener()
    async def on_member_join(self, member):

        config = self.config()

        if not config["modules"]["anti_bot_add"]:
            return

        guild = member.guild

        # BOT CHECK
        if not member.bot:
            return

        async for entry in guild.audit_logs(
            limit=5,
            action=discord.AuditLogAction.bot_add
        ):

            executor = entry.user

            # OWNER BYPASS
            if self.is_owner(executor.id):
                return

            # BAN BOT
            try:
                await guild.ban(member, reason="Anti Bot Add")
            except:
                pass

            # KICK USER WHO ADDED BOT
            try:
                await guild.kick(executor, reason="Added bot")
            except:
                pass

            # NO QUARANTINE FOR OWNERS
            if not self.is_owner(executor.id):
                await self.quarantine(
                    guild,
                    executor,
                    "Added bot"
                )

    # ================= ROLE GIVE / DANGEROUS PERMS =================

    @commands.Cog.listener()
    async def on_member_update(self, before, after):

        config = self.config()

        if not config["modules"]["dangerous_permissions"]:
            return

        if self.is_owner(after.id):
            return

        dangerous = [
            "administrator",
            "ban_members",
            "kick_members",
            "manage_roles",
            "manage_guild",
            "manage_webhooks"
        ]

        changed = []

        for perm in dangerous:

            if getattr(after.guild_permissions, perm, False) and not getattr(before.guild_permissions, perm, False):
                changed.append(perm)

        if changed:

            try:
                await after.kick(reason="Dangerous permissions")
            except:
                pass

            await self.quarantine(
                after.guild,
                after,
                f"Danger perms: {', '.join(changed)}"
            )

    # ================= ROLE DELETE =================

    @commands.Cog.listener()
    async def on_guild_role_delete(self, role):

        config = self.config()

        if not config["modules"]["anti_role_delete"]:
            return

        await send_log(
            role.guild,
            "🗑 Role Deleted",
            role.name
        )

    # ================= CHANNEL DELETE =================

    @commands.Cog.listener()
    async def on_guild_channel_delete(self, channel):

        config = self.config()

        if not config["modules"]["anti_channel_delete"]:
            return

        await send_log(
            channel.guild,
            "🗑 Channel Deleted",
            channel.name
        )

    # ================= WEBHOOK =================

    @commands.Cog.listener()
    async def on_webhooks_update(self, channel):

        config = self.config()

        if not config["modules"]["anti_webhook_spam"]:
            return

        await send_log(
            channel.guild,
            "🪝 Webhook Updated",
            channel.name
        )

async def setup(bot):
    await bot.add_cog(Events(bot))