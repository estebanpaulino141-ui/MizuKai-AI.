
import os
import discord
from discord.ext import commands
from google import genai

DISCORD_TOKEN = os.getenv("DISCORD_TOKEN")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

intents = discord.Intents.default()
intents.message_content = True

bot = commands.Bot(command_prefix="!", intents=intents)

ai = genai.Client(api_key=GEMINI_API_KEY) if GEMINI_API_KEY else None


@bot.event
async def on_ready():
    print(f"MizuKai conectado como {bot.user}")


@bot.command()
async def hola(ctx):
    await ctx.reply("¡Hola! Soy MizuKai 🤖")


@bot.command()
async def pregunta(ctx, *, texto: str):
    if ai is None:
        await ctx.reply("La IA todavía no está configurada.")
        return

    async with ctx.typing():
        try:
            response = ai.models.generate_content(
                model="gemini-2.5-flash",
                contents=texto
            )

            answer = response.text or "No recibí respuesta."

            for i in range(0, len(answer), 1900):
                await ctx.send(answer[i:i + 1900])

        except Exception as e:
            print(e)
            await ctx.reply("Hubo un error consultando la IA.")


if not DISCORD_TOKEN:
    raise RuntimeError("Falta DISCORD_TOKEN")

bot.run(DISCORD_TOKEN)
