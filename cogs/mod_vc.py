from __future__ import annotations

import asyncio
import discord
from discord.ext import commands
from utils.theme import UI


class ModVC(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.command(name="clear")
    async def clear(self, ctx, amount: int = 10):
        deleted = 0
        async for msg in ctx.channel.history(limit=amount + 1):
            if msg.author.id == self.bot.user.id:
                try:
                    await msg.delete()
                    deleted += 1
                except Exception:
                    pass
        await ctx.send(UI.status(f"Deleted `{deleted}` of your messages."), delete_after=4)

    @commands.command(name="ban")
    async def ban(self, ctx, member: discord.Member, *, reason: str = "Banned"):
        await member.ban(reason=reason)
        await self.bot.reply(ctx, UI.status(f"Banned {member.mention}."))

    @commands.command(name="kick")
    async def kick(self, ctx, member: discord.Member, *, reason: str = "Kicked"):
        await member.kick(reason=reason)
        await self.bot.reply(ctx, UI.status(f"Kicked {member.mention}."))

    @commands.command(name="hide")
    async def hide(self, ctx):
        if not ctx.guild:
            return await self.bot.reply(ctx, UI.status("Use this inside a server.", False))
        await ctx.channel.set_permissions(ctx.guild.default_role, view_channel=False)
        await self.bot.reply(ctx, UI.status("Channel hidden."))

    @commands.command(name="unhide")
    async def unhide(self, ctx):
        if not ctx.guild:
            return await self.bot.reply(ctx, UI.status("Use this inside a server.", False))
        await ctx.channel.set_permissions(ctx.guild.default_role, view_channel=True)
        await self.bot.reply(ctx, UI.status("Channel unhidden."))

    @commands.command(name="csrv", aliases=["cloneserver"])
    async def csrv(self, ctx, source_id: int, target_id: int):
        src = self.bot.get_guild(source_id)
        dst = self.bot.get_guild(target_id)
        if not src or not dst:
            return await self.bot.reply(ctx, UI.status("Invalid source or target server ID.", False))

        await self.bot.reply(ctx, UI.status(f"Cloning **{src.name}** → **{dst.name}**..."))

        # 1. Clear target channels
        for ch in list(dst.channels):
            try:
                await ch.delete()
                await asyncio.sleep(0.3)
            except Exception:
                pass

        # 2. Clear target roles
        for role in list(dst.roles):
            if role.is_default() or role.managed:
                continue
            try:
                await role.delete()
                await asyncio.sleep(0.3)
            except Exception:
                pass

        # 3. Clone roles (bottom to top)
        role_map: dict[int, discord.Role] = {src.default_role.id: dst.default_role}
        for role in sorted(src.roles, key=lambda r: r.position):
            if role.is_default() or role.managed:
                continue
            try:
                new_role = await dst.create_role(
                    name=role.name,
                    permissions=role.permissions,
                    colour=role.colour,
                    hoist=role.hoist,
                    mentionable=role.mentionable,
                )
                role_map[role.id] = new_role
                await asyncio.sleep(0.35)
            except Exception:
                pass

        def map_overwrites(channel) -> dict:
            overwrites = {}
            for target, ow in channel.overwrites.items():
                if isinstance(target, discord.Role) and target.id in role_map:
                    overwrites[role_map[target.id]] = ow
            return overwrites

        # 4. Clone categories
        cat_map: dict[int, discord.CategoryChannel] = {}
        for cat in sorted(src.categories, key=lambda c: c.position):
            try:
                new_cat = await dst.create_category(
                    name=cat.name,
                    overwrites=map_overwrites(cat),
                )
                cat_map[cat.id] = new_cat
                await asyncio.sleep(0.35)
            except Exception:
                pass

        # 5. Clone text & voice channels
        for ch in sorted(src.channels, key=lambda c: c.position):
            if isinstance(ch, discord.CategoryChannel):
                continue
            parent = cat_map.get(ch.category_id)
            ow = map_overwrites(ch)
            try:
                if isinstance(ch, discord.TextChannel):
                    await dst.create_text_channel(
                        name=ch.name,
                        category=parent,
                        topic=ch.topic,
                        slowmode_delay=ch.slowmode_delay,
                        nsfw=ch.nsfw,
                        overwrites=ow,
                    )
                elif isinstance(ch, discord.VoiceChannel):
                    await dst.create_voice_channel(
                        name=ch.name,
                        category=parent,
                        user_limit=ch.user_limit,
                        overwrites=ow,
                    )
                await asyncio.sleep(0.35)
            except Exception:
                pass

        # 6. Clone server name & icon
        try:
            icon_bytes = await src.icon.read() if src.icon else None
            await dst.edit(name=src.name, icon=icon_bytes)
        except Exception:
            pass

        try:
            await self.bot.reply(ctx, UI.status(f"Finished cloning **{src.name}**!"))
        except Exception:
            pass

    @commands.command(name="vcjoin")
    async def vcjoin(self, ctx, channel_id: int):
        ch = self.bot.get_channel(channel_id)
        if not isinstance(ch, discord.VoiceChannel):
            return await self.bot.reply(ctx, UI.status("Invalid voice channel ID.", False))
        await ch.guild.change_voice_state(channel=ch, self_mute=True, self_deaf=True)
        await self.bot.reply(ctx, UI.status(f"Joined **{ch.name}**."))

    @commands.command(name="vcleave")
    async def vcleave(self, ctx):
        if not ctx.guild:
            return await self.bot.reply(ctx, UI.status("Use this inside a server.", False))
        await ctx.guild.change_voice_state(channel=None)
        await self.bot.reply(ctx, UI.status("Disconnected from VC."))

    @commands.command(name="vckick")
    async def vckick(self, ctx, member: discord.Member):
        await member.edit(voice_channel=None)
        await self.bot.reply(ctx, UI.status(f"Disconnected {member.mention} from VC."))

    @commands.command(name="vcmute")
    async def vcmute(self, ctx, member: discord.Member):
        await member.edit(mute=True)
        await self.bot.reply(ctx, UI.status(f"Server-muted {member.mention}."))

    @commands.command(name="vcunmute")
    async def vcunmute(self, ctx, member: discord.Member):
        await member.edit(mute=False)
        await self.bot.reply(ctx, UI.status(f"Unmuted {member.mention}."))

    @commands.command(name="vcdeafen")
    async def vcdeafen(self, ctx, member: discord.Member):
        await member.edit(deafen=True)
        await self.bot.reply(ctx, UI.status(f"Server-deafened {member.mention}."))

    @commands.command(name="vcundeafen")
    async def vcundeafen(self, ctx, member: discord.Member):
        await member.edit(deafen=False)
        await self.bot.reply(ctx, UI.status(f"Undeafened {member.mention}."))

    @commands.command(name="vcmove")
    async def vcmove(self, ctx, member: discord.Member, channel_id: int):
        ch = self.bot.get_channel(channel_id)
        if not isinstance(ch, discord.VoiceChannel):
            return await self.bot.reply(ctx, UI.status("Invalid voice channel ID.", False))
        await member.edit(voice_channel=ch)
        await self.bot.reply(ctx, UI.status(f"Moved {member.mention} to **{ch.name}**."))

    @commands.command(name="vcmoveall")
    async def vcmoveall(self, ctx, from_id: int, to_id: int):
        src = self.bot.get_channel(from_id)
        dst = self.bot.get_channel(to_id)
        if not isinstance(src, discord.VoiceChannel) or not isinstance(dst, discord.VoiceChannel):
            return await self.bot.reply(ctx, UI.status("Invalid voice channel IDs.", False))
        count = 0
        for m in list(src.members):
            try:
                await m.edit(voice_channel=dst)
                count += 1
            except Exception:
                pass
        await self.bot.reply(ctx, UI.status(f"Moved `{count}` members to **{dst.name}**."))

    @commands.command(name="vclimit")
    async def vclimit(self, ctx, limit: int, channel_id: int):
        ch = self.bot.get_channel(channel_id)
        if not isinstance(ch, discord.VoiceChannel):
            return await self.bot.reply(ctx, UI.status("Invalid voice channel ID.", False))
        await ch.edit(user_limit=max(0, min(99, limit)))
        await self.bot.reply(ctx, UI.status(f"Set **{ch.name}** limit to `{limit}`."))


async def setup(bot):
    await bot.add_cog(ModVC(bot))
