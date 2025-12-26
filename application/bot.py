import os
import random
import discord
from discord.ext import commands

# ===================== НАСТРОЙКИ =====================
TOKEN = "MTQ1Mzg4NzE0MTA0OTQwNTUyMg.Gx2p1S.rkMmcEtttBJPo_lnm2G82ygeOSbkumjvVlNX3g"

CHANNEL_ID = 1452972033540489297
MODERATOR_ROLE_ID = 1453527882201694258

FAMILY_ROLE_ID = 1453883467971694642
REDUX_ROLE_ID  = 1452974500068196454

PANEL_BANNER_FILE = "banner.png"
FAMILY_WELCOME_IMAGE_FILE = "welcome.png"

FAMILY_WELCOME_TEXT = "Семья OVERDOSE приветствует тебя,"

PHRASES = [
    "А я че ебу что ли? Welcome! by Eternal",
    "Как меня всё заебало... by Berlin",
    "Я этого бота всё ебал. Работаю за бутылку вина и пачку чапы by dzrst",
    "Здарова заебал by Technics",
    "Ачо амири такие злые... by WhyLevix"
]

intents = discord.Intents.all()
intents.message_content = True  # для чтения истории/контента
bot = commands.Bot(command_prefix="!", intents=intents)

PANEL_TITLE = "Заявки в семью"
PANEL_FOOTER = "OVERDOSE RMRP"

# ===================== PANEL EMBED =====================

def build_family_panel_embed() -> discord.Embed:
    embed = discord.Embed(
        title=PANEL_TITLE,
        description=(
            "👋 **Путь в семью начинается здесь!**\n\n"
            "• Уведомление о приглашении на обзвон обычно отправляется в личные сообщения. "
            "Если ЛС закрыты, оно отправляется в канал — `#` 👇.\n"
            "• В этот канал также приходят уведомления об отказе в наборе.\n\n"
            "Обычно заявки обрабатываются в течение **3–7 дней** — всё зависит от того, "
            "насколько загружены наши рекрутеры на данный момент.\n\n"
            "Подать заявку можно только при открытом наборе.\n"
            "Если не выходит — набор закрыт. Внимательно прочтите сообщение ниже."
        ),
        color=discord.Color.from_rgb(255, 170, 0)
    )
    embed.set_footer(text=PANEL_FOOTER)
    embed.set_image(url="attachment://banner.png")
    return embed


def is_panel_message(msg: discord.Message) -> bool:
    """Проверяем, что это именно наша панель."""
    if msg.author.id != bot.user.id:
        return False
    if not msg.embeds:
        return False

    e = msg.embeds[0]
    if (e.title or "") != PANEL_TITLE:
        return False

    footer_text = (e.footer.text if e.footer else "") or ""
    if footer_text != PANEL_FOOTER:
        return False

    # Доп. признак — есть кнопки (view/components)
    if not msg.components:
        return False

    return True


async def delete_old_panels(channel: discord.TextChannel, limit: int = 50) -> int:
    """Удаляет старые панельные сообщения бота. Возвращает кол-во удалённых."""
    deleted = 0
    async for msg in channel.history(limit=limit):
        if is_panel_message(msg):
            try:
                await msg.delete()
                deleted += 1
            except:
                pass
    return deleted



async def send_panel_message(channel: discord.TextChannel):
    embed = build_family_panel_embed()
    view = ApplicationView()

    if os.path.exists(PANEL_BANNER_FILE):
        file = discord.File(PANEL_BANNER_FILE, filename="banner.png")
        await channel.send(file=file, embed=embed, view=view)
    else:
        await channel.send(embed=embed, view=view)

# ===================== МОДАЛКА =====================

class ApplicationModal(discord.ui.Modal):
    def __init__(self, app_type: str):
        super().__init__(title=f"Заявка: {app_type}")
        self.app_type = app_type

        if app_type == "Семья":
            self.q1 = discord.ui.TextInput(
                label="Имя, возраст (ООС)",
                placeholder="Например: Иван, 18",
                required=True,
                max_length=64
            )
            self.q2 = discord.ui.TextInput(
                label="Никнейм в игре",
                placeholder="Введите ник",
                required=True,
                max_length=64
            )
            self.q3 = discord.ui.TextInput(
                label="Откат (2-3) с серверных активностей (4+ мин)",
                style=discord.TextStyle.paragraph,
                placeholder="Ссылки на откаты (2-3), каждый от 4 минут",
                required=True,
                max_length=1000
            )
            self.q4 = discord.ui.TextInput(
                label="Откат с бизваров/территорий (ревик) (4+ мин)",
                style=discord.TextStyle.paragraph,
                placeholder="Ссылка(и) на откат, от 4 минут",
                required=True,
                max_length=1000
            )
            self.add_item(self.q1)
            self.add_item(self.q2)
            self.add_item(self.q3)
            self.add_item(self.q4)
        else:  # Redux
            self.q1 = discord.ui.TextInput(
                label="Цель получения Redux'a",
                style=discord.TextStyle.paragraph,
                placeholder="Зачем вам Redux?",
                required=True,
                max_length=500
            )
            self.q2 = discord.ui.TextInput(
                label="Оставите ли вы отзыв?",
                placeholder="Да/Нет + пару слов",
                required=True,
                max_length=200
            )
            self.q3 = discord.ui.TextInput(
                label="Готовы ли вы играть с кайфом?",
                placeholder="Да/Нет",
                required=True,
                max_length=50
            )
            self.add_item(self.q1)
            self.add_item(self.q2)
            self.add_item(self.q3)

    async def on_submit(self, interaction: discord.Interaction):
        answers: list[tuple[str, str]] = []
        for item in self.children:
            if isinstance(item, discord.ui.TextInput):
                answers.append((item.label, item.value))

        await interaction.response.send_message(
            "Выберите ваш режим:",
            view=GameStyleView(self.app_type, answers),
            ephemeral=True
        )

# ===================== SELECT =====================

class GameStyleSelect(discord.ui.Select):
    def __init__(self, app_type: str, answers: list[tuple[str, str]]):
        self.app_type = app_type
        self.answers = answers

        options = [
            discord.SelectOption(label="Competitive", description="bizwar"),
            discord.SelectOption(label="RP-content", description="налёты, квартиры, закладки"),
        ]

        if app_type != "Redux":
            options.append(discord.SelectOption(label="Media", description="Twitch, YouTube, TikTok"))

        super().__init__(
            placeholder="Выберите ваш режим",
            min_values=1,
            max_values=1,
            options=options
        )

    async def callback(self, interaction: discord.Interaction):
        style = self.values[0]
        await interaction.response.defer(ephemeral=True)

        ok = await create_ticket(
            interaction=interaction,
            app_type=self.app_type,
            answers=self.answers,
            style=style
        )

        if ok:
            await interaction.followup.send("✅ Ваша заявка отправлена модераторам!", ephemeral=True)
        else:
            await interaction.followup.send("❌ Не удалось создать тикет. Проверь права бота и роль модераторов.", ephemeral=True)

        self.view.stop()
        for item in self.view.children:
            item.disabled = True
        try:
            await interaction.message.edit(view=self.view)
        except:
            pass


class GameStyleView(discord.ui.View):
    def __init__(self, app_type: str, answers: list[tuple[str, str]]):
        super().__init__(timeout=120)
        self.add_item(GameStyleSelect(app_type, answers))

# ===================== КНОПКИ =====================

class ApplicationView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(label="Заявка в семью GTA 5", style=discord.ButtonStyle.primary, emoji="📝")
    async def family(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_modal(ApplicationModal("Семья"))

    @discord.ui.button(label="Заявка на Redux", style=discord.ButtonStyle.secondary, emoji="🧩")
    async def redux(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_modal(ApplicationModal("Redux"))

# ===================== СОЗДАНИЕ ТИКЕТА =====================

async def create_ticket(
    interaction: discord.Interaction,
    app_type: str,
    answers: list[tuple[str, str]],
    style: str
) -> bool:
    guild = interaction.guild
    if guild is None:
        return False

    moderator_role = guild.get_role(MODERATOR_ROLE_ID)
    if moderator_role is None:
        return False

    overwrites = {
        guild.default_role: discord.PermissionOverwrite(view_channel=False),
        interaction.user: discord.PermissionOverwrite(view_channel=True, send_messages=True, read_message_history=True),
        moderator_role: discord.PermissionOverwrite(view_channel=True, send_messages=True, read_message_history=True),
    }

    safe_name = interaction.user.name.lower().replace(" ", "-")[:20]
    channel_name = f"заявка-{safe_name}"

    try:
        channel = await guild.create_text_channel(
            name=channel_name,
            overwrites=overwrites,
            reason="Создание тикета заявки"
        )
    except:
        return False

    embed = discord.Embed(title=f"Заявка: {app_type}", color=discord.Color.blue())
    for label, value in answers:
        embed.add_field(name=label, value=value if value else "—", inline=False)
    embed.add_field(name="Режим", value=style, inline=False)
    embed.set_footer(text=f"От {interaction.user} (ID: {interaction.user.id})")

    await channel.send(embed=embed, view=ModeratorView(interaction.user, app_type))
    return True

# ===================== МОДЕРАЦИЯ =====================

class ModeratorView(discord.ui.View):
    def __init__(self, user: discord.Member, app_type: str):
        super().__init__(timeout=None)
        self.user = user
        self.app_type = app_type

    def _is_moderator(self, member: discord.Member) -> bool:
        return any(r.id == MODERATOR_ROLE_ID for r in getattr(member, "roles", []))

    async def _deny(self, interaction: discord.Interaction):
        # отвечаем только если ещё не отвечали
        if interaction.response.is_done():
            await interaction.followup.send("❌ У тебя нет прав.", ephemeral=True)
        else:
            await interaction.response.send_message("❌ У тебя нет прав.", ephemeral=True)

    @discord.ui.button(label="Принять", style=discord.ButtonStyle.success)
    async def accept(self, interaction: discord.Interaction, button: discord.ui.Button):
        # ✅ доступ только модерам
        if not isinstance(interaction.user, discord.Member) or not self._is_moderator(interaction.user):
            await self._deny(interaction)
            return

        guild = interaction.guild
        if guild is None:
            await interaction.response.send_message("❌ Ошибка сервера.", ephemeral=True)
            return

        role_id = REDUX_ROLE_ID if self.app_type == "Redux" else FAMILY_ROLE_ID
        role = guild.get_role(role_id)
        if role is None:
            await interaction.response.send_message("❌ Роль не найдена.", ephemeral=True)
            return

        try:
            await self.user.add_roles(role, reason=f"Заявка принята: {self.app_type}")
        except discord.Forbidden:
            await interaction.response.send_message("❌ Нет прав на выдачу роли (или роль выше роли бота).", ephemeral=True)
            return
        except Exception:
            await interaction.response.send_message("❌ Ошибка при выдаче роли.", ephemeral=True)
            return

        # ЛС пользователю (для Семьи: текст + картинка)
        try:
            phrase = random.choice(PHRASES)
            if self.app_type == "Семья" and os.path.exists(FAMILY_WELCOME_IMAGE_FILE):
                file = discord.File(FAMILY_WELCOME_IMAGE_FILE, filename="welcome.png")
                await self.user.send(content=f"{FAMILY_WELCOME_TEXT}\n{phrase}", file=file)
            else:
                await self.user.send(f"✅ Ваша заявка принята.\n{phrase}")
        except:
            pass

        try:
            await interaction.response.send_message("✅ **Заявка принята.**", ephemeral=True)
        except:
            pass

        try:
            await interaction.channel.delete(reason="Заявка принята")
        except:
            pass

    @discord.ui.button(label="Отклонить", style=discord.ButtonStyle.danger)
    async def reject(self, interaction: discord.Interaction, button: discord.ui.Button):
        # ✅ доступ только модерам
        if not isinstance(interaction.user, discord.Member) or not self._is_moderator(interaction.user):
            await self._deny(interaction)
            return

        try:
            await self.user.send("❌ Ваша заявка отклонена.")
        except:
            pass

        # если кик не нужен — можешь убрать
        try:
            await self.user.kick(reason="Заявка отклонена")
        except:
            pass

        try:
            await interaction.response.send_message("❌ **Заявка отклонена.**", ephemeral=True)
        except:
            pass

        try:
            await interaction.channel.delete(reason="Заявка отклонена")
        except:
            pass


# ===================== СТАРТ =====================

@bot.event
async def on_ready():
    print(f"Бот запущен как {bot.user}")
    channel = bot.get_channel(CHANNEL_ID)
    if not channel:
        return

    # 🔥 Удаляем старую панель(и) и отправляем новую
    deleted = await delete_old_panels(channel, limit=50)
    print(f"Удалено старых панелей: {deleted}")

    await send_panel_message(channel)


bot.run(TOKEN)
