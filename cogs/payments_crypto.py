from __future__ import annotations

import io
import aiohttp
import discord
import qrcode
from discord.ext import commands
from utils.storage import load_config
from utils.theme import UI


class PaymentsCrypto(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.command(name="upi")
    async def upi(self, ctx):
        val = load_config().get("upi_1", "")
        await self.bot.reply(ctx, UI.status(f"UPI ID: `{val}`") if val else UI.status("Set UPI first with `.setupi`.", False))

    @commands.command(name="upi2")
    async def upi2(self, ctx):
        val = load_config().get("upi_2", "")
        await self.bot.reply(ctx, UI.status(f"UPI 2: `{val}`") if val else UI.status("Set UPI 2 with `.setupi2`.", False))

    @commands.command(name="qr")
    async def qr(self, ctx):
        val = load_config().get("qr_1", "")
        await self.bot.reply(ctx, val if val else UI.status("Set QR 1 first with `.setqr`.", False))

    @commands.command(name="qr2")
    async def qr2(self, ctx):
        val = load_config().get("qr_2", "")
        await self.bot.reply(ctx, val if val else UI.status("Set QR 2 with `.setqr2`.", False))

    @commands.command(name="upiqr")
    async def upiqr(self, ctx, amount: float = 0, *, note: str = "Payment"):
        upi = load_config().get("upi_1", "")
        if not upi:
            return await self.bot.reply(ctx, UI.status("Set UPI first with `.setupi`.", False))
        uri = f"upi://pay?pa={upi}&pn=Nova&am={amount}&cu=INR&tn={note}" if amount > 0 else f"upi://pay?pa={upi}&pn=Nova&cu=INR"
        img = qrcode.make(uri)
        buf = io.BytesIO()
        img.save(buf, format="PNG")
        buf.seek(0)
        await ctx.send(f"UPI: `{upi}` | Amount: `₹{amount:g}`", file=discord.File(buf, "upiqr.png"))

    @commands.command(name="paycard")
    async def paycard(self, ctx):
        cfg = load_config()
        rows = [
            ("UPI", f"`{cfg.get('upi_1') or 'Not set'}`"),
            ("LTC", f"`{cfg.get('ltc_addy_1') or 'Not set'}`"),
            ("Binance", f"`{cfg.get('binance_id') or 'Not set'}`"),
        ]
        await self.bot.reply(ctx, UI.card("Payment Details", rows, icon="money"))

    @commands.command(name="vouch")
    async def vouch(self, ctx, *, text: str):
        await self.bot.reply(ctx, f"+vouch {ctx.author.mention} {text}")

    @commands.command(name="math")
    async def calc(self, ctx, *, expr: str):
        allowed = set("0123456789+-*/(). %")
        if not set(expr).issubset(allowed):
            return await self.bot.reply(ctx, UI.status("Invalid expression.", False))
        try:
            res = eval(expr, {"__builtins__": {}}, {})
            await self.bot.reply(ctx, UI.status(f"`{expr}` = **`{res}`**"))
        except Exception as e:
            await self.bot.reply(ctx, UI.status(f"Math error: `{e}`", False))

    @commands.command(name="addy")
    async def addy(self, ctx):
        val = load_config().get("ltc_addy_1", "")
        await self.bot.reply(ctx, UI.status(f"LTC Address: `{val}`") if val else UI.status("Set LTC with `.setaddy`.", False))

    @commands.command(name="addy2")
    async def addy2(self, ctx):
        val = load_config().get("ltc_addy_2", "")
        await self.bot.reply(ctx, UI.status(f"LTC Address 2: `{val}`") if val else UI.status("Set LTC 2 with `.setaddy2`.", False))

    @commands.command(name="binid")
    async def binid(self, ctx):
        val = load_config().get("binance_id", "")
        await self.bot.reply(ctx, UI.status(f"Binance ID: `{val}`") if val else UI.status("Set Binance ID with `.setbinid`.", False))

    async def _price(self, ctx, coin_id: str, label: str):
        url = f"https://api.coingecko.com/api/v3/simple/price?ids={coin_id}&vs_currencies=usd,inr"
        async with aiohttp.ClientSession() as s:
            async with s.get(url, timeout=8) as r:
                d = (await r.json()).get(coin_id, {})
                usd = d.get("usd", "N/A")
                inr = d.get("inr", "N/A")
                rows = [("USD", f"`${usd}`"), ("INR", f"`₹{inr}`")]
                await self.bot.reply(ctx, UI.card(f"{label} Price", rows, icon="money"))

    @commands.command(name="ltc")
    async def ltc(self, ctx):
        await self._price(ctx, "litecoin", "LTC")

    @commands.command(name="btc")
    async def btc(self, ctx):
        await self._price(ctx, "bitcoin", "BTC")

    @commands.command(name="sol")
    async def sol(self, ctx):
        await self._price(ctx, "solana", "SOL")

    @commands.command(name="usdt")
    async def usdt(self, ctx):
        await self._price(ctx, "tether", "USDT")

    @commands.command(name="xrp")
    async def xrp(self, ctx):
        await self._price(ctx, "ripple", "XRP")

    @commands.command(name="bal")
    async def bal(self, ctx, address: str):
        bal_url = f"https://api.blockcypher.com/v1/ltc/main/addrs/{address}/balance"
        price_url = "https://api.coingecko.com/api/v3/simple/price?ids=litecoin&vs_currencies=usd,inr"
        async with aiohttp.ClientSession() as s:
            async with s.get(bal_url, timeout=8) as r:
                if r.status != 200:
                    return await self.bot.reply(ctx, UI.status("Invalid LTC address.", False))
                d = await r.json()

            usd_rate, inr_rate = 0.0, 0.0
            try:
                async with s.get(price_url, timeout=8) as pr:
                    if pr.status == 200:
                        pd = (await pr.json()).get("litecoin", {})
                        usd_rate = float(pd.get("usd", 0))
                        inr_rate = float(pd.get("inr", 0))
            except Exception:
                pass

        confirmed = d.get("balance", 0) / 1e8
        unconfirmed = d.get("unconfirmed_balance", 0) / 1e8
        total_recv = d.get("total_received", 0) / 1e8
        tx_count = d.get("final_n_tx", 0)

        rows = [
            ("Address", f"`{address}`"),
            ("Confirmed", f"`{confirmed:.6f} LTC` (`${confirmed * usd_rate:,.2f}` | `₹{confirmed * inr_rate:,.2f}`)"),
            ("Unconfirmed", f"`{unconfirmed:.6f} LTC` (`${unconfirmed * usd_rate:,.2f}`)"),
            ("Total Received", f"`{total_recv:.6f} LTC` (`${total_recv * usd_rate:,.2f}`)"),
            ("Transactions", f"`{tx_count}`"),
        ]
        await self.bot.reply(ctx, UI.card("LTC Wallet Balance", rows, icon="money"))

    @commands.command(name="mybal")
    async def mybal(self, ctx):
        addr = load_config().get("ltc_addy_1", "")
        if not addr:
            return await self.bot.reply(ctx, UI.status("Set LTC address with `.setaddy`.", False))
        await self.bal(ctx, addr)


async def setup(bot):
    await bot.add_cog(PaymentsCrypto(bot))
