
import os
import discord
from discord.ext import commands
from google import genai

# =====================================
# CONFIGURACIÓN DE MIZUKI
# =====================================

DISCORD_TOKEN = os.getenv("DISCORD_TOKEN")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

MODEL = "gemini-2.5-flash"

intents = discord.Intents.default()
intents.message_content = True

bot = commands.Bot(
    command_prefix="!",
    intents=intents,
    help_command=None
)

ai = genai.Client(api_key=GEMINI_API_KEY) if GEMINI_API_KEY else None


# =====================================
# SISTEMA DE RESPUESTAS
# =====================================

async def enviar_texto(ctx, texto):
    texto = str(texto)

    for i in range(0, len(texto), 1900):
        await ctx.send(texto[i:i + 1900])


async def consultar_ia(ctx, instrucciones):
    if ai is None:
        await ctx.reply("La IA todavía no está configurada.")
        return

    async with ctx.typing():
        try:
            response = ai.models.generate_content(
                model=MODEL,
                contents=instrucciones
            )

            respuesta = response.text or "No recibí una respuesta."

            await enviar_texto(ctx, respuesta)

        except Exception as error:
            print(f"Error de Gemini: {error}")
            await ctx.reply(
                "Ocurrió un error consultando la IA."
            )


# =====================================
# EVENTOS
# =====================================

@bot.event
async def on_ready():
    print(f"Mizuki conectado como {bot.user}")
    print("Sistemas iniciados correctamente.")


# =====================================
# COMANDOS BÁSICOS
# =====================================

@bot.command()
async def hola(ctx):
    await ctx.reply("¡Hola! Soy Mizuki 🤖")


@bot.command()
async def pregunta(ctx, *, texto: str):
    await consultar_ia(ctx, texto)


@bot.command()
async def ayuda(ctx):
    mensaje = """
🤖 **MIZUKI - CENTRO DE COMANDOS**

📚 **Inteligencia artificial**
!hola
!pregunta [tu pregunta]

💻 **Programación**
!programar [qué quieres programar]

📱 **Aplicaciones Android**
!crearapp [describe tu aplicación]

🎮 **Videojuegos**
!creajuego [describe tu videojuego]

🛠️ **Corrección de código**
!corregir [pega tu código y explica el error]

Mizuki está en desarrollo.
"""
    await ctx.reply(mensaje)


# =====================================
# ASISTENTE DE PROGRAMACIÓN
# =====================================

@bot.command()
async def programar(ctx, *, tarea: str):
    prompt = f"""
Eres Mizuki, un asistente experto en programación.

Tu trabajo es ayudar a desarrollar software.

TAREA:
{tarea}

INSTRUCCIONES:
- Proporciona código funcional.
- Explica dónde colocar cada archivo.
- Explica cómo ejecutar el código.
- Detecta posibles errores.
- Utiliza herramientas gratuitas cuando sea posible.
- No inventes funciones ni dependencias.
"""
    await consultar_ia(ctx, prompt)


# =====================================
# GENERADOR DE APLICACIONES ANDROID
# =====================================

@bot.command()
async def crearapp(ctx, *, idea: str):
    prompt = f"""
Eres Mizuki, un desarrollador experto en Android.

OBJETIVO:
Crear una aplicación Android basada en esta idea:

{idea}

REQUISITOS:
- Prioriza Android.
- Utiliza Kotlin y Android Studio.
- Puedes utilizar Java cuando sea necesario.
- Organiza el proyecto por archivos.
- Incluye las rutas de cada archivo.
- Proporciona código completo.
- Incluye las dependencias necesarias.
- Explica cómo compilar e instalar la aplicación.
- Prioriza herramientas gratuitas y de código abierto.
- No inventes dependencias ni APIs.

Entrega una estructura clara y ordenada.
"""
    await consultar_ia(ctx, prompt)


# =====================================
# GENERADOR DE VIDEOJUEGOS
# =====================================

@bot.command()
async def creajuego(ctx, *, idea: str):
    prompt = f"""
Eres Mizuki, un desarrollador profesional de videojuegos.

VIDEOJUEGO:
{idea}

REQUISITOS:
- Puedes desarrollar juegos 2D y 3D.
- Prioriza herramientas gratuitas.
- Puedes utilizar Godot, Unity u otros motores.
- Explica la estructura del proyecto.
- Genera código funcional.
- Separa el código por archivos.
- Explica cómo ejecutar el videojuego.
- Incluye mecánicas, controles y sistemas necesarios.

Entrega una solución organizada.
"""
    await consultar_ia(ctx, prompt)


# =====================================
# CORRECTOR DE CÓDIGO
# =====================================

@bot.command()
async def corregir(ctx, *, codigo: str):
    prompt = f"""
Eres Mizuki, un experto en depuración de software.

Analiza el siguiente código:

{codigo}

Tu trabajo:
1. Identificar errores.
2. Explicar por qué ocurren.
3. Proporcionar una versión corregida.
4. Explicar cómo solucionar el problema.
5. Evitar modificar partes que ya funcionan.
"""
    await consultar_ia(ctx, prompt)


# =====================================
# INICIO DEL BOT
# =====================================

if not DISCORD_TOKEN:
    raise RuntimeError("Falta DISCORD_TOKEN")

bot.run(DISCORD_TOKEN)
