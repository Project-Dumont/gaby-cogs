from .masonmute import MasonMute

async def setup(bot):
    await bot.add_cog(MasonMute(bot))
