import discord
from discord.ext import commands
from PIL import Image, ImageDraw, ImageFont

TOKEN = "MTQ1MzQ5NTY3MDUxNzI3MjY0OA.Gy1kSF.A6vPmpxDq-fvF4MQ8oqshvxLedg15wbZZqh5qE"
WELCOME_CHANNEL_ID = 1453515045945479220  # ID канала

intents = discord.Intents.default()
intents.members = True

bot = commands.Bot(command_prefix="!", intents=intents)


@bot.event
async def on_ready():
    print(f"Бот запущен как {bot.user}")


@bot.event
async def on_member_join(member):
    # Загружаем картинку
    img = Image.open("background.png").convert("RGBA")
    draw = ImageDraw.Draw(img)

    # Шрифт
    font = ImageFont.truetype("font.ttf", 64)

    text = f"{member.name}, ку-кусики"

    # Позиция текста
    x, y = 65, img.height // 2 - 200

    draw.text((x, y), text, font=font, fill=(255, 255, 255))

    # Сохраняем
    img.save("welcome.png")

    channel = bot.get_channel(WELCOME_CHANNEL_ID)
    await channel.send(
        content=f"👋 Добро пожаловать, {member.mention}!",
        file=discord.File("welcome.png")
    )


bot.run(TOKEN)
