
import os
import io
import zipfile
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

    while len(texto) > 1900:
        corte = texto.rfind("\n", 0, 1900)

        if corte < 500:
            corte = 1900

        await ctx.send(texto[:corte])
        texto = texto[corte:].lstrip()

    if texto:
        await ctx.send(texto)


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
            await ctx.reply("Ocurrió un error consultando la IA.")


# =====================================
# EVENTOS
# =====================================

@bot.event
async def on_ready():
    print(f"Mizuki conectado como {bot.user}")
    print("Sistemas iniciados correctamente.")


@bot.event
async def on_command_error(ctx, error):
    if isinstance(error, commands.CommandNotFound):
        return

    if isinstance(error, commands.MissingRequiredArgument):
        await ctx.reply("Faltan datos para ejecutar ese comando.")
        return

    if isinstance(error, commands.CommandOnCooldown):
        await ctx.reply("Espera un momento antes de volver a usarlo.")
        return

    print(f"Error de comando: {error}")
    await ctx.reply("Ocurrió un error ejecutando el comando.")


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

📚 INTELIGENCIA ARTIFICIAL
!hola
!pregunta [pregunta]

💻 PROGRAMACIÓN
!programar [tarea]
!corregir [código]
!analizar [código o proyecto]
!mejorar [código]
!explicar [código]
!depurar [error o código]

📱 ANDROID
!crearapp [idea]

🎮 VIDEOJUEGOS
!creajuego [idea]

📦 PROYECTOS
!contenido [responde a un ZIP]
!estructura [describe tu proyecto]
!documentar [proyecto o código]

Mizuki continúa en desarrollo.
"""
    await ctx.reply(mensaje)


# =====================================
# PROGRAMACIÓN
# =====================================

@bot.command()
async def programar(ctx, *, tarea: str):
    prompt = f"""
Eres Mizuki, un asistente experto en programación.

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


@bot.command()
async def analizar(ctx, *, contenido: str):
    prompt = f"""
Analiza este código o proyecto como un desarrollador experto.

CONTENIDO:
{contenido}

Entrega:
1. Descripción general.
2. Funciones existentes.
3. Estructura.
4. Problemas encontrados.
5. Posibles mejoras.
6. Recomendaciones.
"""
    await consultar_ia(ctx, prompt)


@bot.command()
async def mejorar(ctx, *, codigo: str):
    prompt = f"""
Eres un ingeniero de software.

Mejora el siguiente código:

{codigo}

Requisitos:
- Conserva su funcionamiento original.
- Mejora organización y rendimiento.
- Evita dependencias innecesarias.
- Corrige errores evidentes.
- Explica los cambios.
- Entrega el código actualizado.
"""
    await consultar_ia(ctx, prompt)


@bot.command()
async def explicar(ctx, *, codigo: str):
    prompt = f"""
Explica detalladamente el siguiente código:

{codigo}

Incluye:
- Qué hace.
- Cómo funciona.
- Para qué sirve cada parte.
- Qué tecnologías utiliza.
- Cómo se puede ejecutar.
"""
    await consultar_ia(ctx, prompt)


@bot.command()
async def depurar(ctx, *, codigo: str):
    prompt = f"""
Eres un especialista en depuración.

Investiga el siguiente código o error:

{codigo}

Identifica:
1. Posibles causas.
2. Errores.
3. Soluciones.
4. Código corregido cuando sea posible.
5. Cómo comprobar la solución.
"""
    await consultar_ia(ctx, prompt)


@bot.command()
async def corregir(ctx, *, codigo: str):
    prompt = f"""
Corrige este código:

{codigo}

1. Identifica los errores.
2. Explica por qué ocurren.
3. Entrega el código corregido.
4. Conserva las funciones que ya funcionan.
"""
    await consultar_ia(ctx, prompt)


# =====================================
# APLICACIONES ANDROID
# =====================================

@bot.command()
async def crearapp(ctx, *, idea: str):
    prompt = f"""
Eres Mizuki, desarrollador experto en Android.

IDEA:
{idea}

REQUISITOS:
- Prioriza Kotlin y Jetpack Compose.
- Organiza el proyecto por archivos.
- Incluye rutas completas.
- Proporciona código completo.
- Incluye dependencias necesarias.
- Explica cómo compilar e instalar.
- Prioriza herramientas gratuitas.
- No inventes APIs ni dependencias.
"""
    await consultar_ia(ctx, prompt)


# =====================================
# VIDEOJUEGOS
# =====================================

@bot.command()
async def creajuego(ctx, *, idea: str):
    prompt = f"""
Eres Mizuki, desarrollador de videojuegos 2D y 3D.

IDEA:
{idea}

REQUISITOS:
- Prioriza herramientas gratuitas.
- Considera Godot y otros motores adecuados.
- Organiza el proyecto.
- Separa el código por archivos.
- Incluye mecánicas y controles.
- Explica cómo ejecutar el juego.
"""
    await consultar_ia(ctx, prompt)


# =====================================
# ESTRUCTURA DE PROYECTOS
# =====================================

@bot.command()
async def estructura(ctx, *, proyecto: str):
    prompt = f"""
Diseña la estructura profesional de este proyecto:

{proyecto}

Incluye:
- Carpetas.
- Archivos.
- Función de cada archivo.
- Dependencias.
- Arquitectura recomendada.
"""
    await consultar_ia(ctx, prompt)


# =====================================
# DOCUMENTACIÓN
# =====================================

@bot.command()
async def documentar(ctx, *, proyecto: str):
    prompt = f"""
Genera documentación técnica para este proyecto:

{proyecto}

Incluye:
- Descripción.
- Instalación.
- Requisitos.
- Estructura.
- Funciones.
- Ejecución.
- Solución de problemas.
"""
    await consultar_ia(ctx, prompt)


# =====================================
# INSPECTOR DE ARCHIVOS ZIP
# =====================================

@bot.command()
async def contenido(ctx):
    if not ctx.message.reference:
        await ctx.reply(
            "Responde al mensaje que contiene el ZIP "
            "y escribe !contenido."
        )
        return

    try:
        mensaje = await ctx.channel.fetch_message(
            ctx.message.reference.message_id
        )

        archivos = [
            archivo for archivo in mensaje.attachments
            if archivo.filename.lower().endswith(".zip")
        ]

        if not archivos:
            await ctx.reply("No encontré ningún ZIP en ese mensaje.")
            return

        archivo = archivos[0]

        if archivo.size > 15 * 1024 * 1024:
            await ctx.reply("El ZIP supera el límite de 15 MB.")
            return

        datos = await archivo.read()

        with zipfile.ZipFile(io.BytesIO(datos)) as zip_file:
            nombres = zip_file.namelist()

            if len(nombres) > 500:
                await ctx.reply("El ZIP contiene demasiados elementos.")
                return

            resultado = [
                f"📦 **Contenido de {archivo.filename}**",
                ""
            ]

            for nombre in nombres:
                if nombre.endswith("/"):
                    resultado.append(f"📁 {nombre}")
                else:
                    resultado.append(f"📄 {nombre}")

            resultado.append("")
            resultado.append(
                f"Total: {len(nombres)} elementos"
            )

            await enviar_texto(ctx, "\n".join(resultado))

    except zipfile.BadZipFile:
        await ctx.reply("El archivo ZIP no es válido.")

    except Exception as error:
        print(f"Error inspeccionando ZIP: {error}")
        await ctx.reply("No pude inspeccionar el archivo.")


# =====================================
# INICIO DEL BOT
# =====================================

if not DISCORD_TOKEN:
    raise RuntimeError("Falta DISCORD_TOKEN")

bot.run(DISCORD_TOKEN)
