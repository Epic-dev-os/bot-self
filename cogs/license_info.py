from __future__ import annotations

from discord.ext import commands
from utils.theme import UI


class LicenseInfo(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.command(name="license", aliases=["lic"])
    async def license_status(self, ctx):
        uid = self.bot.user.id if self.bot.user else "N/A"
        msg = UI.card(
            "License Status",
            [
                ("Plan", "`LIFETIME`"),
                ("Bound Account", f"`{uid}`"),
                ("Expires", "`Lifetime (Never)`"),
                ("Key ID", "`LIFETIME-NOLIC`"),
            ],
            icon="diamond",
        )
        await self.bot.reply(ctx, msg)


async def setup(bot):
    await bot.add_cog(LicenseInfo(bot))
