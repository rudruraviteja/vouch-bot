import discord
from discord.ext import commands
from discord import app_commands
import json
import os

intents = discord.Intents.default()
intents.members = True

bot = commands.Bot(command_prefix="!", intents=intents)

VOUCH_FILE = "vouches.json"
VOUCH_CHANNEL_ID = 1468819865971195904  # change this


def load_vouches():
    if not os.path.exists(VOUCH_FILE):
        return {}
    with open(VOUCH_FILE, "r") as f:
        return json.load(f)


def save_vouches(data):
    with open(VOUCH_FILE, "w") as f:
        json.dump(data, f, indent=4)


class VouchModal(discord.ui.Modal):
    def __init__(self, user, stars):
        super().__init__(title="Submit Your Vouch")
        self.user = user
        self.stars = stars

        self.message = discord.ui.TextInput(
            label="Message",
            placeholder="Your feedback...",
            max_length=300
        )
        self.add_item(self.message)

    async def on_submit(self, interaction: discord.Interaction):
        data = load_vouches()
        uid = str(self.user.id)

        if uid not in data:
            data[uid] = []

        data[uid].append({
            "from": interaction.user.id,
            "stars": self.stars,
            "message": self.message.value
        })

        save_vouches(data)

        total = len(data[uid])
        stars_text = "⭐" * self.stars

        embed = discord.Embed(
            title="Vouch Submitted!",
            description=stars_text,
            color=discord.Color.gold()
        )
        embed.add_field(name="Message", value=self.message.value, inline=False)
        embed.add_field(name="Vouch by:", value=interaction.user.mention, inline=False)
        embed.add_field(name="Total Vouches", value=f"⭐ {total}", inline=False)
        embed.set_thumbnail(url=self.user.display_avatar.url)
        embed.set_footer(text="🚀 Only use if you have purchased")

        channel = bot.get_channel(VOUCH_CHANNEL_ID)
        await channel.send(embed=embed)

        await interaction.response.send_message(
            "✅ Your vouch has been submitted!",
            ephemeral=True
        )


class StarButtons(discord.ui.View):
    def __init__(self, user):
        super().__init__(timeout=60)
        self.user = user

    async def star_click(self, interaction, stars):
        await interaction.response.send_modal(VouchModal(self.user, stars))

    @discord.ui.button(label="⭐", style=discord.ButtonStyle.secondary)
    async def one(self, interaction, button):
        await self.star_click(interaction, 1)

    @discord.ui.button(label="⭐⭐", style=discord.ButtonStyle.secondary)
    async def two(self, interaction, button):
        await self.star_click(interaction, 2)

    @discord.ui.button(label="⭐⭐⭐", style=discord.ButtonStyle.secondary)
    async def three(self, interaction, button):
        await self.star_click(interaction, 3)

    @discord.ui.button(label="⭐⭐⭐⭐", style=discord.ButtonStyle.secondary)
    async def four(self, interaction, button):
        await self.star_click(interaction, 4)

    @discord.ui.button(label="⭐⭐⭐⭐⭐", style=discord.ButtonStyle.success)
    async def five(self, interaction, button):
        await self.star_click(interaction, 5)


@bot.tree.command(name="vouch", description="Vouch for a user")
async def vouch(interaction: discord.Interaction, user: discord.Member):
    embed = discord.Embed(
        title="Submit a Vouch",
        description="Select a star rating below ⭐",
        color=discord.Color.blurple()
    )
    embed.set_thumbnail(url=user.display_avatar.url)

    await interaction.response.send_message(
        embed=embed,
        view=StarButtons(user),
        ephemeral=True
    )


@bot.tree.command(name="vouches", description="Check total vouches of a user")
async def vouches(interaction: discord.Interaction, user: discord.Member):
    data = load_vouches()
    total = len(data.get(str(user.id), []))

    await interaction.response.send_message(
        f"⭐ **{user.mention} has {total} vouches**",
        ephemeral=True
    )


@bot.event
async def on_ready():
    await bot.tree.sync()
    print(f"Logged in as {bot.user}")


import os
bot.run(os.getenv("BOT_TOKEN"))

