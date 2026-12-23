from datetime import timedelta

import discord
from redbot.core import checks, commands, Config


class MasonMute(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.config = Config.get_conf(self, identifier=1116202615)
        self.config.register_guild(target=None, channel=None, count=0)

    @commands.group()
    @commands.guild_only()
    async def mute(self, ctx):
        """Muta alguém."""

    # cooldown só conta depois que os argumentos forem válidos
    @mute.command(cooldown_after_parsing=True)
    @commands.cooldown(1, 3600, commands.BucketType.guild)
    async def mason(self, ctx, minutos: commands.Range[int, 1, 5], *, motivo: str = "Sem motivo"):
        """Muta o mason por 1-5 minutos. Cooldown de 60m."""
        conf = self.config.guild(ctx.guild)
        target = ctx.guild.get_member(await conf.target())
        if target is None:
            ctx.command.reset_cooldown(ctx)
            return await ctx.send("O mason não tá no servidor (ou não foi configurado).")

        try:
            await target.timeout(timedelta(minutes=minutos), reason=f"{ctx.author}: {motivo}")
        except discord.HTTPException:
            ctx.command.reset_cooldown(ctx)
            return await ctx.send("Não consegui mutar o mason (falta permissão?).")

        count = await conf.count() + 1
        await conf.count.set(count)
        await ctx.send(f"{target.mention} foi mutado por {minutos}m. Total: {count}")

        channel = ctx.guild.get_channel(await conf.channel() or 0)
        if channel is None:
            return

        embed = discord.Embed(color=discord.Color.orange(), timestamp=discord.utils.utcnow())
        embed.set_author(name=f"Case {count} | Mute | {target.name}", icon_url=target.display_avatar.url)
        embed.add_field(name="User", value=target.mention)
        embed.add_field(name="Moderator", value=ctx.author.mention)
        embed.add_field(name="Length", value=f"{minutos} minute{'s' if minutos > 1 else ''}")
        embed.add_field(name="Reason", value=motivo[:1024], inline=False)
        embed.set_footer(text=f"ID: {target.id}")
        await channel.send(embed=embed)

    @commands.group(name="mason", invoke_without_command=True)
    @commands.guild_only()
    async def mason_count(self, ctx):
        """Quantas vezes o mason foi mutado."""
        count = await self.config.guild(ctx.guild).count()
        await ctx.send(f"O mason já foi mutado {count} vezes.")

    @mason_count.command(name="config")
    @checks.admin()
    async def mason_config(self, ctx, alvo: discord.User, canal: discord.TextChannel):
        """Configura o alvo (menção ou ID) e o canal dos logs de mute."""
        conf = self.config.guild(ctx.guild)
        await conf.target.set(alvo.id)
        await conf.channel.set(canal.id)
        await ctx.send(f"Alvo: {alvo.mention} | Canal: {canal.mention}", allowed_mentions=discord.AllowedMentions.none())
