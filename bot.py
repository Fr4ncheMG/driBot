import discord
from discord.ext import commands
import re
import time

TOKEN = "TMTQ1MDIxOTU5NjMxMjM0NjY5NQ.GmsGA9.GUG-TrIZ22iMKl2Of5LR4Hsk2nYOjGZLuEeeBA"

# CONFIGURACIÓN
LINK_LIMIT = 2          # links permitidos
TIME_WINDOW = 10        # segundos
TIMEOUT_MINUTES = 30    # castigo
LOG_CHANNEL_ID = 1234567890  # canal para logs

intents = discord.Intents.default()
intents.message_content = True
intents.members = True

bot = commands.Bot(command_prefix="!", intents=intents)

# Regex para detectar links
LINK_REGEX = re.compile(r"(https?://|www\.)\S+", re.IGNORECASE)

# Memoria de mensajes
user_links = {}

@bot.event
async def on_ready():
    print(f"✅ Bot conectado como {bot.user}")

@bot.event
async def on_message(message):
    if message.author.bot:
        return

    if LINK_REGEX.search(message.content):
        now = time.time()
        user_id = message.author.id

        if user_id not in user_links:
            user_links[user_id] = []

        # Guardamos el tiempo del link
        user_links[user_id].append(now)

        # Limpiamos links viejos
        user_links[user_id] = [
            t for t in user_links[user_id]
            if now - t <= TIME_WINDOW
        ]

        # Si supera el límite
        if len(user_links[user_id]) >= LINK_LIMIT:
            try:
                await message.delete()

                timeout_until = discord.utils.utcnow() + discord.timedelta(minutes=TIMEOUT_MINUTES)
                await message.author.edit(timed_out_until=timeout_until)

                log_channel = bot.get_channel(LOG_CHANNEL_ID)
                if log_channel:
                    await log_channel.send(
                        f"🚨 **ANTISPAM ACTIVADO**\n"
                        f"👤 Usuario: {message.author} (`{message.author.id}`)\n"
                        f"⛔ Enviado demasiados links\n"
                        f"🔇 Timeout: {TIMEOUT_MINUTES} minutos"
                    )

                print(f"[ANTISPAM] {message.author} bloqueado por links")

            except Exception as e:
                print("Error al castigar:", e)

            return

    await bot.process_commands(message)

bot.run(TOKEN)
