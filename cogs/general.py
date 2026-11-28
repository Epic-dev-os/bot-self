from __future__ import annotations

import time
import aiohttp
import discord
from discord.ext import commands
from utils.storage import load_config
from utils.theme import UI


class General(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.command(name="menu", aliases=["help", "allcmds"])
    async def menu(self, ctx):
        rows = [
            ("Config", "`.setupi` `.setupi2` `.setqr` `.setqr2` `.setaddy` `.setaddy2` `.setbinid` `.setsrvlink` `.setprefix` `.autodel` `.deltrigger` `.theme` `.alias` `.license` `.restart`"),
            ("General", "`.selfbot` `.srvlink` `.snipe [i]` `.esnipe [i]` `.ghostping` `.srvinfo` `.user_info [user]` `.avatar [user]` `.banner [user]` `.icon` `.stickertoimg` `.meaning <word>`"),
            ("Account", "`.leaveallgroups` `.closealldms` `.deleteallfriends`"),
            ("Payments", "`.upi` `.upi2` `.qr` `.qr2` `.upiqr [amt] [note]` `.binid` `.paycard` `.vouch <text>` `.math <expr>`"),
            ("Crypto", "`.addy` `.addy2` `.bal <addr>` `.mybal` `.ltc` `.btc` `.sol` `.usdt` `.xrp`"),
            ("Automation", "`.afk [reason]` `.smartafk [reason]` `.unafk` `.setgreet <msg>` `.cleargreet` `.spam <cnt> <msg>` `.stopspam` `.play` `.watch` `.listen` `.stream` `.stopactivity`"),
            ("Mod & VC", "`.ban` `.kick` `.clear` `.hide` `.unhide` `.vcjoin <id>` `.vcleave` `.vckick` `.vcmute` `.vcunmute` `.vcdeafen` `.vcundeafen` `.vcmove` `.vcmoveall` `.vclimit`"),
            ("Tools & Fun", "`.ai <prompt>` `.resetai` `.setprompt <text>` `.checkmcip <ip>` `.joke` `.rizz [@user]` `.nitro` `.iphone <@user>` `.impersonate <@user> <text>`"),
            ("NSFW", "`.hass` `.ass` `.boobs` `.lewdneko` `.blowjob` `.hentai`"),
        ]
        await self.bot.reply(ctx, UI.card("Command Hub", rows, icon="brand"))

    @commands.command(name="srvlink")
    async def srvlink(self, ctx):
        val = load_config().get("server_link", "")
        await self.bot.reply(ctx, val if val else UI.status("Set server link first with `.setsrvlink`.", False))

    @commands.command(name="selfbot")
    async def selfbot_info(self, ctx):
        up = int(time.time() - self.bot.start_time)
        rows = [
            ("User", f"`{self.bot.user}`"),
            ("Guilds", f"`{len(self.bot.guilds)}`"),
            ("Uptime", f"`{up // 3600}h {(up % 3600) // 60}m {up % 60}s`"),
            ("Ping", f"`{round(self.bot.latency * 1000)}ms`"),
        ]
        await self.bot.reply(ctx, UI.card("Selfbot Info", rows, icon="spark"))

    @commands.command(name="snipe")
    async def snipe(self, ctx, index: int = 1):
        items = self.bot.snipes.get(ctx.channel.id, [])
        if not items or index < 1 or index > len(items):
            return await self.bot.reply(ctx, UI.status("Nothing to snipe here.", False))
        s = items[index - 1]
        await self.bot.reply(ctx, UI.card(f"Snipe #{index}", [("Author", s["author"]), ("Content", s["content"]), ("Time", s["time"])]))

    @commands.command(name="esnipe")
    async def esnipe(self, ctx, index: int = 1):
        items = self.bot.esnipes.get(ctx.channel.id, [])
        if not items or index < 1 or index > len(items):
            return await self.bot.reply(ctx, UI.status("No edited messages here.", False))
        s = items[index - 1]
        await self.bot.reply(ctx, UI.card(f"Edit Snipe #{index}", [("Author", s["author"]), ("Before", s["before"]), ("After", s["after"])]))

    @commands.command(name="ghostping")
    async def ghostping(self, ctx):
        items = self.bot.ghost_pings.get(ctx.channel.id, [])
        if not items:
            return await self.bot.reply(ctx, UI.status("No ghost pings recorded.", False))
        g = items[0]
        await self.bot.reply(ctx, UI.card("Last Ghost Ping", [("Author", g["author"]), ("Message", g["content"]), ("Time", g["time"])]))

    @commands.command(name="srvinfo")
    async def srvinfo(self, ctx):
        if not ctx.guild:
            return await self.bot.reply(ctx, UI.status("Use inside a server.", False))
        g = ctx.guild
        rows = [("Name", g.name), ("ID", f"`{g.id}`"), ("Members", f"`{g.member_count}`"), ("Channels", f"`{len(g.channels)}`")]
        await self.bot.reply(ctx, UI.card("Server Info", rows))

    @commands.command(name="user_info")
    async def user_info(self, ctx, user: discord.User | None = None):
        u = user or ctx.author
        rows = [("Name", str(u)), ("ID", f"`{u.id}`"), ("Created", f"<t:{int(u.created_at.timestamp())}:D>")]
        await self.bot.reply(ctx, UI.card("User Info", rows))

    @commands.command(name="avatar")
    async def avatar(self, ctx, user: discord.User | None = None):
        u = user or ctx.author
        await self.bot.reply(ctx, u.display_avatar.url)

    @commands.command(name="banner")
    async def banner(self, ctx, user: discord.User | None = None):
        target = user or ctx.author
        banner_url = None

        try:
            profile = await self.bot.fetch_user_profile(target.id)
            if profile.banner:
                banner_url = profile.banner.url
        except Exception:
            try:
                u = await self.bot.fetch_user(target.id)
                if u.banner:
                    banner_url = u.banner.url
            except Exception as e:
                return await self.bot.reply(ctx, UI.status(f"Could not fetch banner: `{e}`", False))

        if not banner_url:
            return await self.bot.reply(ctx, UI.status(f"**{target.name}** has no banner.", False))

        await self.bot.reply(ctx, banner_url)

    @commands.command(name="icon")
    async def icon(self, ctx):
        if not ctx.guild or not ctx.guild.icon:
            return await self.bot.reply(ctx, UI.status("No server icon.", False))
        await self.bot.reply(ctx, ctx.guild.icon.url)

    @commands.command(name="stickertoimg")
    async def stickertoimg(self, ctx):
        stickers = ctx.message.stickers
        if not stickers and ctx.message.reference:
            try:
                ref = await ctx.channel.fetch_message(ctx.message.reference.message_id)
                stickers = ref.stickers
            except Exception:
                pass
        if not stickers:
            return await self.bot.reply(ctx, UI.status("Reply to a message with a sticker.", False))
        await self.bot.reply(ctx, stickers[0].url)

    @commands.command(name="leaveallgroups")
    async def leaveallgroups(self, ctx):
        count = 0
        for ch in list(self.bot.private_channels):
            if isinstance(ch, discord.GroupChannel):
                try:
                    await ch.leave()
                    count += 1
                except Exception:
                    pass
        await self.bot.reply(ctx, UI.status(f"Left `{count}` group DMs."))

    @commands.command(name="closealldms")
    async def closealldms(self, ctx):
        count = 0
        for ch in list(self.bot.private_channels):
            if isinstance(ch, discord.DMChannel):
                try:
                    await ch.close()
                    count += 1
                except Exception:
                    pass
        await self.bot.reply(ctx, UI.status(f"Closed `{count}` DMs."))

    @commands.command(name="deleteallfriends")
    async def deleteallfriends(self, ctx):
        count = 0
        for friend in list(self.bot.friends):
            try:
                await friend.delete()
                count += 1
            except Exception:
                pass
        await self.bot.reply(ctx, UI.status(f"Removed `{count}` friends."))

    @commands.command(name="meaning")
    async def meaning(self, ctx, *, word: str):
        url = f"https://api.dictionaryapi.dev/api/v2/entries/en/{word.strip()}"
        async with aiohttp.ClientSession() as s:
            async with s.get(url) as r:
                if r.status != 200:
                    return await self.bot.reply(ctx, UI.status(f"No definition found for `{word}`.", False))
                d = await r.json()
                defn = d[0]["meanings"][0]["definitions"][0]["definition"]
                await self.bot.reply(ctx, UI.card(f"Meaning: {word}", [("Definition", defn)]))


async def setup(bot):
    await bot.add_cog(General(bot))
