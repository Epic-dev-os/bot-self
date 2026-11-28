from __future__ import annotations

import asyncio
import time
import discord
from discord.ext import commands
from utils.storage import load_config
from utils.theme import UI


class Automation(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.afk_reason: str | None = None
        self.smart_afk = False
        self._spam_tasks: dict[int, bool] = {}

    @commands.command(name="afk")
    async def afk(self, ctx, *, reason: str = "AFK"):
        self.afk_reason = reason
        self.smart_afk = False
        await self.bot.reply(ctx, UI.status(f"AFK enabled: **{reason}**"))

    @commands.command(name="smartafk")
    async def smartafk(self, ctx, *, reason: str = "AFK"):
        self.afk_reason = reason
        self.smart_afk = True
        await self.bot.reply(ctx, UI.status(f"Smart AFK enabled: **{reason}**"))

    @commands.command(name="unafk")
    async def unafk(self, ctx):
        self.afk_reason = None
        self.smart_afk = False
        await self.bot.reply(ctx, UI.status("AFK disabled."))

    @commands.command(name="setgreet")
    async def setgreet(self, ctx, *, text: str):
        data = self.bot.store.load("greet", {"msg": "", "seen": []})
        data["msg"] = text
        self.bot.store.save("greet", data)
        await self.bot.reply(ctx, UI.status("First-DM greeting saved."))

    @commands.command(name="cleargreet")
    async def cleargreet(self, ctx):
        self.bot.store.save("greet", {"msg": "", "seen": []})
        await self.bot.reply(ctx, UI.status("First-DM greeting cleared."))

    @commands.command(name="spam")
    async def spam(self, ctx, count: int, *, text: str):
        if count < 1:
            return await self.bot.reply(ctx, UI.status("Count must be at least 1.", False))
        self._spam_tasks[ctx.channel.id] = True
        for _ in range(count):
            if not self._spam_tasks.get(ctx.channel.id):
                break
            await ctx.send(text)
            await asyncio.sleep(0.6)
        self._spam_tasks.pop(ctx.channel.id, None)

    @commands.command(name="stopspam")
    async def stopspam(self, ctx):
        self._spam_tasks[ctx.channel.id] = False
        await self.bot.reply(ctx, UI.status("Stopped spam in this channel."))

    @commands.Cog.listener()
    async def on_message(self, message: discord.Message):
        if not self.bot.user:
            return
        if message.author.id == self.bot.user.id:
            if self.smart_afk and not message.content.startswith(str(self.bot.command_prefix)):
                self.afk_reason = None
                self.smart_afk = False
            return

        if self.afk_reason and (self.bot.user in message.mentions or isinstance(message.channel, discord.DMChannel)):
            try:
                await message.reply(f"I'm currently AFK: **{self.afk_reason}**")
            except Exception:
                pass

        if isinstance(message.channel, discord.DMChannel):
            data = self.bot.store.load("greet", {"msg": "", "seen": []})
            if data.get("msg") and message.author.id not in data.get("seen", []):
                data.setdefault("seen", []).append(message.author.id)
                self.bot.store.save("greet", data)
                text = (
                    data["msg"]
                    .replace("{user}", message.author.mention)
                    .replace("{name}", message.author.name)
                    .replace("{time}", time.strftime("%H:%M"))
                    .replace("{upi}", load_config().get("upi_1", ""))
                )
                try:
                    await message.channel.send(text)
                except Exception:
                    pass

    @commands.command(name="play")
    async def play_status(self, ctx, *, title: str):
        await self.bot.change_presence(activity=discord.Game(name=title))
        await self.bot.reply(ctx, UI.status(f"Playing **{title}**"))

    @commands.command(name="watch")
    async def watch_status(self, ctx, *, title: str):
        await self.bot.change_presence(activity=discord.Activity(type=discord.ActivityType.watching, name=title))
        await self.bot.reply(ctx, UI.status(f"Watching **{title}**"))

    @commands.command(name="listen")
    async def listen_status(self, ctx, *, title: str):
        await self.bot.change_presence(activity=discord.Activity(type=discord.ActivityType.listening, name=title))
        await self.bot.reply(ctx, UI.status(f"Listening to **{title}**"))

    @commands.command(name="stream")
    async def stream_status(self, ctx, *, title: str):
        await self.bot.change_presence(activity=discord.Streaming(name=title, url="https://www.twitch.tv/discord"))
        await self.bot.reply(ctx, UI.status(f"Streaming **{title}**"))

    @commands.command(name="stopactivity")
    async def stop_activity(self, ctx):
        await self.bot.change_presence(activity=None)
        await self.bot.reply(ctx, UI.status("Activity status cleared."))


async def setup(bot):
    await bot.add_cog(Automation(bot))
