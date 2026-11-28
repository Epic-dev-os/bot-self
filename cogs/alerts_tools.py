from __future__ import annotations

import random
import aiohttp
import discord
from discord.ext import commands
from utils.storage import load_config
from utils.theme import UI


class AlertsTools(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.ai_history: list[dict] = []
        self.system_prompt = "You are a helpful, concise assistant."

    @commands.command(name="ai")
    async def ai(self, ctx, *, prompt: str):
        cfg = load_config()
        key = cfg.get("ai_api_key", "")
        if not key or key.startswith("OPTIONAL_"):
            return await self.bot.reply(ctx, UI.status("Set `ai_api_key` in config.json first.", False))
        self.ai_history.append({"role": "user", "content": prompt})
        payload = {
            "model": cfg.get("ai_model", "gemini-2.5-flash"),
            "messages": [{"role": "system", "content": self.system_prompt}] + self.ai_history[-10:],
        }
        headers = {"Authorization": f"Bearer {key}", "Content-Type": "application/json"}
        try:
            async with aiohttp.ClientSession() as s:
                async with s.post(cfg.get("ai_base_url"), json=payload, headers=headers, timeout=20) as r:
                    d = await r.json()
                    if r.status != 200 or "choices" not in d:
                        err = d.get("error", {}).get("message", f"HTTP {r.status}") if isinstance(d, dict) else f"HTTP {r.status}"
                        return await self.bot.reply(ctx, UI.status(f"AI error: `{err}`", False))
                    ans = d["choices"][0]["message"]["content"]
                    self.ai_history.append({"role": "assistant", "content": ans})
                    await self.bot.reply(ctx, ans[:1900])
        except Exception as e:
            await self.bot.reply(ctx, UI.status(f"AI request failed: `{e}`", False))

    @commands.command(name="resetai")
    async def resetai(self, ctx):
        self.ai_history.clear()
        await self.bot.reply(ctx, UI.status("AI memory cleared."))

    @commands.command(name="setprompt")
    async def setprompt(self, ctx, *, text: str):
        self.system_prompt = text
        await self.bot.reply(ctx, UI.status("AI system prompt updated."))

    @commands.command(name="checkmcip")
    async def checkmcip(self, ctx, ip: str):
        async with aiohttp.ClientSession() as s:
            async with s.get(f"https://api.mcsrvstat.us/3/{ip}", timeout=8) as r:
                d = await r.json()
                if not d.get("online"):
                    return await self.bot.reply(ctx, UI.status(f"`{ip}` is **Offline**.", False))
                p = d.get("players", {})
                rows = [("IP", f"`{ip}`"), ("Players", f"`{p.get('online', 0)}/{p.get('max', 0)}`"), ("Version", f"`{d.get('version', 'N/A')}`")]
                await self.bot.reply(ctx, UI.card("Minecraft Server", rows))

    @commands.command(name="joke")
    async def joke(self, ctx):
        fallback = [
            ("Why do programmers prefer dark mode?", "Because light attracts bugs."),
            ("Why did the developer go broke?", "Because he used up all his cache."),
        ]
        setup_t, punch = random.choice(fallback)
        try:
            url = "https://v2.jokeapi.dev/joke/Any?blacklistFlags=nsfw,racist,sexist&type=twopart"
            async with aiohttp.ClientSession() as s:
                async with s.get(url, timeout=8) as r:
                    if r.status == 200:
                        d = await r.json()
                        if "setup" in d and "delivery" in d:
                            setup_t, punch = d["setup"], d["delivery"]
        except Exception:
            pass
        await self.bot.reply(ctx, UI.card("Joke", [("Setup", setup_t), ("Punchline", f"||{punch}||")], icon="star"))

    @commands.command(name="rizz")
    async def rizz(self, ctx, user: discord.User | None = None):
        lines = [
            "Are you a Wi-Fi signal? Because I'm feeling a strong connection.",
            "Do you have a map? I keep getting lost in your eyes.",
            "Are you made of copper and tellurium? Because you're Cu-Te.",
            "If beauty were time, you'd be an eternity.",
            "Is your name Google? Because you've got everything I've been searching for.",
            "Are you a magician? Because whenever I look at you, everyone else disappears.",
            "Do you believe in love at first sight, or should I walk by again?",
            "You must be tired, because you've been running through my mind all day.",
            "Are you a bank loan? Because you've got my interest.",
            "Even without gravity on Earth, I'd still fall for you.",
        ]
        line = random.choice(lines)
        prefix = f"{user.mention} " if user else ""
        await self.bot.reply(ctx, f"{prefix}{line}")

    @commands.command(name="nitro")
    async def fake_nitro(self, ctx):
        chars = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"
        await self.bot.reply(ctx, f"https://discord.gift/{''.join(random.choices(chars, k=16))}")

    @commands.command(name="iphone")
    async def fake_iphone(self, ctx, user: discord.User):
        msg = UI.card("Apple Gift Delivery", [("Recipient", user.mention), ("Item", "`iPhone 17 Pro Max (1TB)`"), ("Status", "`Dispatched`")], icon="spark")
        await self.bot.reply(ctx, msg)

    @commands.command(name="impersonate")
    async def impersonate(self, ctx, user: discord.Member, *, text: str):
        if not ctx.guild:
            return await self.bot.reply(ctx, UI.status("Use this inside a server.", False))
        wh = await ctx.channel.create_webhook(name=user.display_name)
        await wh.send(content=text, username=user.display_name, avatar_url=user.display_avatar.url)
        await wh.delete()


async def setup(bot):
    await bot.add_cog(AlertsTools(bot))
