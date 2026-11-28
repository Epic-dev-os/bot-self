from __future__ import annotations

import aiohttp
from discord.ext import commands
from utils.theme import UI


class NSFW(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    async def _fetch(self, ctx, endpoint: str):
        url = f"https://nekobot.xyz/api/image?type={endpoint}"
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(url, timeout=10) as resp:
                    if resp.status != 200:
                        return await self.bot.reply(ctx, UI.status("API error. Try again later.", False))
                    data = await resp.json()
                    img_url = data.get("message")
                    if not img_url:
                        return await self.bot.reply(ctx, UI.status("No image returned.", False))
                    await self.bot.reply(ctx, img_url)
        except Exception as e:
            await self.bot.reply(ctx, UI.status(f"Failed to fetch image: `{e}`", False))

    @commands.command(name="hass")
    async def hass(self, ctx):
        await self._fetch(ctx, "hass")

    @commands.command(name="ass")
    async def ass(self, ctx):
        await self._fetch(ctx, "ass")

    @commands.command(name="boobs")
    async def boobs(self, ctx):
        await self._fetch(ctx, "boobs")

    @commands.command(name="lewdneko")
    async def lewdneko(self, ctx):
        await self._fetch(ctx, "hneko")

    @commands.command(name="blowjob")
    async def blowjob(self, ctx):
        await self._fetch(ctx, "blowjob")

    @commands.command(name="hentai")
    async def hentai(self, ctx):
        await self._fetch(ctx, "hentai")


async def setup(bot):
    await bot.add_cog(NSFW(bot))