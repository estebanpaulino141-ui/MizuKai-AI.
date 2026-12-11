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

MODEL = "gemini-3.5-flash-lite"

intents = discord.Intents.default()
intents.message_content = True

bot = commands.Bot(
    command_prefix="!",
    intents=intents,
    help_command=None
)

ai = genai.Client(api_key=GEMINI_API_KEY) if GEMINI_API_KEY else None


# =====================================
# CONFIGURACIÓN DE ARCHIVOS
# =====================================

EXTENSIONES_CODIGO = (
    ".kt", ".java", ".py", ".js", ".ts",
    ".html", ".css", ".json", ".xml",
    ".gradle", ".kts", ".txt", ".md",
    ".gd", ".cs", ".cpp", ".h"
)

MAX_ZIP = 20 * 1024 * 1024
MAX_CONTENIDO_ZIP = 8 * 1024 * 1024
MAX_ARCHIVOS_ZIP = 150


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
        await ctx.reply(
            "La IA todavía no está configurada. "
            "Revisa GEMINI_API_KEY."
        )
        return

    async with ctx.typing():
        try:
            response = ai.models.generate_content(
                model=MODEL,
                contents=instrucciones
            )

            respuesta = response.text

            if not respuesta:
                respuesta = "Gemini no devolvió una respuesta."

            await enviar_texto(ctx, respuesta)

        except Exception as error:
            print(f"Error de Gemini: {error}")

            await ctx.reply(
                "No pude consultar Gemini. "
                "Revisa la consola de FadeHost."
            )


# =====================================
# LECTOR SEGURO DE PROYECTOS ZIP
# =====================================

async def obtener_zip_referenciado(ctx):

    if not ctx.message.reference:
        raise ValueError(
            "Responde al mensaje que contiene el ZIP."
        )

    mensaje = await ctx.channel.fetch_message(
        ctx.message.reference.message_id
    )

    archivos = [
        a for a in mensaje.attachments
        if a.filename.lower().endswith(".zip")
    ]

    if not archivos:
        raise ValueError("No encontré ningún ZIP.")

    archivo = archivos[0]

    if archivo.size > MAX_ZIP:
        raise ValueError("El ZIP supera los 20 MB.")

    datos = await archivo.read()

    try:
        zip_file = zipfile.ZipFile(
            io.BytesIO(datos)
        )

        elementos = zip_file.infolist()

        if len(elementos) > MAX_ARCHIVOS_ZIP:
            zip_file.close()
            raise ValueError(
                "El ZIP contiene demasiados elementos."
            )

        total = sum(
            item.file_size for item in elementos
        )

        if total > MAX_CONTENIDO_ZIP:
            zip_file.close()
            raise ValueError(
                "El contenido del ZIP supera los 8 MB."
            )

        return archivo.filename, zip_file

    except zipfile.BadZipFile:
        raise ValueError("El ZIP no es válido.")


# =====================================
# EVENTOS
# =====================================

@bot.event
async def on_ready():

    print(f"Mizuki conectado como {bot.user}")
    print(f"Modelo de IA: {MODEL}")
    print("Sistemas iniciados correctamente.")


@bot.event
async def on_command_error(ctx, error):

    if isinstance(error, commands.CommandNotFound):
        return

    if isinstance(error, commands.MissingRequiredArgument):
        await ctx.reply(
            "Faltan datos para ejecutar ese comando."
        )
        return

    if isinstance(error, commands.CommandOnCooldown):
        await ctx.reply(
            "Espera un momento antes de volver a usarlo."
        )
        return

    print(f"Error de comando: {error}")

    await ctx.reply(
        "Ocurrió un error ejecutando el comando."
    )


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
🤖 MIZUKI - CENTRO DE COMANDOS

📚 INTELIGENCIA ARTIFICIAL
!hola
!pregunta [pregunta]

💻 PROGRAMACIÓN
!programar [tarea]
!corregir [código]
!analizar [código]
!mejorar [código]
!explicar [código]
!depurar [error o código]

📱 ANDROID
!crearapp [idea]

🎮 VIDEOJUEGOS
!creajuego [idea]

📦 PROYECTOS ZIP
!contenido
!analizar
!leerarchivo [ruta]

🛠️ HERRAMIENTAS
!estructura [proyecto]
!documentar [proyecto]

Para analizar un ZIP, responde al mensaje
que contiene el archivo y escribe !analizar.

Para leer un archivo, responde al ZIP y escribe:
!leerarchivo ruta/del/archivo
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
- Organiza el trabajo por etapas.
"""

    await consultar_ia(ctx, prompt)


@bot.command()
async def corregir(ctx, *, codigo: str):

    prompt = f"""
Eres Mizuki, experto en depuración.

Analiza este código:

{codigo}

1. Identifica errores.
2. Explica por qué ocurren.
3. Proporciona una versión corregida.
4. Conserva las funciones que ya funcionan.
5. Explica cómo comprobar la solución.
"""

    await consultar_ia(ctx, prompt)


@bot.command()
async def analizar(ctx, *, contenido: str = None):

    if not contenido and ctx.message.reference:

        try:
            nombre, zip_file = await obtener_zip_referenciado(ctx)

            try:
                archivos_leidos = []
                limite_total = 180000
                seleccionados = 0

                for item in zip_file.infolist():

                    if item.is_dir():
                        continue

                    ruta = item.filename.replace("\\", "/")
                    partes = ruta.lower().split("/")

                    if any(
                        parte in (
                            "build",
                            ".gradle",
                            ".git",
                            "node_modules"
                        )
                        for parte in partes
                    ):
                        continue

                    if not ruta.lower().endswith(
                        EXTENSIONES_CODIGO
                    ):
                        continue

                    if item.file_size > 80000:
                        continue

                    if seleccionados >= 12:
                        break

                    datos = zip_file.read(item)

                    texto = datos.decode(
                        "utf-8",
                        errors="replace"
                    )

                    if len(texto) > limite_total:
                        break

                    archivos_leidos.append(
                        f"\n--- ARCHIVO: {ruta} ---\n{texto}"
                    )

                    limite_total -= len(texto)
                    seleccionados += 1

                if not archivos_leidos:
                    await ctx.reply(
                        "No encontré archivos de código compatibles."
                    )
                    return

                prompt = f"""
Eres Mizuki, un ingeniero de software.

Analiza este proyecto:
{nombre}

CONTENIDO DE LOS ARCHIVOS:
{"".join(archivos_leidos)}

INSTRUCCIONES:
1. Explica qué hace el proyecto.
2. Examina sus archivos principales.
3. Detecta errores posibles.
4. Revisa sus dependencias.
5. Recomienda mejoras.
6. Explica cómo compilarlo.
7. No inventes archivos ni funciones.
8. Diferencia errores confirmados de posibles problemas.
"""

                await consultar_ia(ctx, prompt)

            finally:
                zip_file.close()

            return

        except ValueError as error:
            await ctx.reply(str(error))
            return

        except Exception as error:
            print(f"Error analizando ZIP: {error}")
            await ctx.reply("No pude analizar el proyecto.")
            return

    if not contenido:

        await ctx.reply(
            "Escribe !analizar [código] o responde a un ZIP."
        )
        return

    prompt = f"""
Analiza este código como un desarrollador experto:

{contenido}

Explica su funcionamiento, detecta errores
y recomienda mejoras.
"""

    await consultar_ia(ctx, prompt)


@bot.command()
async def mejorar(ctx, *, codigo: str):

    prompt = f"""
Eres un ingeniero de software.

Mejora este código:

{codigo}

REQUISITOS:
- Conserva su funcionamiento original.
- Mejora su organización.
- Corrige errores evidentes.
- Evita dependencias innecesarias.
- Explica los cambios.
- Entrega el código actualizado.
"""

    await consultar_ia(ctx, prompt)


@bot.command()
async def explicar(ctx, *, codigo: str):

    prompt = f"""
Explica detalladamente este código:

{codigo}

Incluye:
- Qué hace.
- Cómo funciona.
- Para qué sirve cada parte.
- Qué tecnologías utiliza.
- Cómo ejecutarlo.
"""

    await consultar_ia(ctx, prompt)


@bot.command()
async def depurar(ctx, *, codigo: str):

    prompt = f"""
Eres un especialista en depuración.

Investiga este código o error:

{codigo}

1. Identifica posibles causas.
2. Explica los errores.
3. Proporciona soluciones.
4. Corrige el código cuando sea posible.
5. Explica cómo comprobar la solución.
"""

    await consultar_ia(ctx, prompt)


# =====================================
# GENERADOR DE APLICACIONES ANDROID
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
- Incluye las dependencias necesarias.
- Explica cómo compilar e instalar.
- Prioriza herramientas gratuitas.
- No inventes APIs ni dependencias.
- Comprueba la coherencia entre archivos.
"""

    await consultar_ia(ctx, prompt)


# =====================================
# GENERADOR DE VIDEOJUEGOS
# =====================================

@bot.command()
async def creajuego(ctx, *, idea: str):

    prompt = f"""
Eres Mizuki, desarrollador de videojuegos 2D y 3D.

VIDEOJUEGO:
{idea}

REQUISITOS:
- Prioriza herramientas gratuitas.
- Considera Godot y otros motores adecuados.
- Organiza el proyecto por archivos.
- Incluye mecánicas y controles.
- Genera código funcional.
- Explica cómo ejecutar el juego.
- No inventes dependencias.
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

    try:
        nombre, zip_file = await obtener_zip_referenciado(ctx)

        try:
            resultado = [
                f"📦 Contenido de {nombre}",
                ""
            ]

            for item in zip_file.infolist():

                if item.is_dir():
                    resultado.append(
                        f"📁 {item.filename}"
                    )
                else:
                    resultado.append(
                        f"📄 {item.filename}"
                    )

            resultado.append("")
            resultado.append(
                f"Total: {len(zip_file.infolist())} elementos"
            )

            await enviar_texto(
                ctx,
                "\n".join(resultado)
            )

        finally:
            zip_file.close()

    except ValueError as error:
        await ctx.reply(str(error))

    except Exception as error:
        print(f"Error inspeccionando ZIP: {error}")
        await ctx.reply("No pude inspeccionar el archivo.")


# =====================================
# LECTOR DE ARCHIVOS INDIVIDUALES
# =====================================

@bot.command()
async def leerarchivo(ctx, *, ruta: str):

    try:
        nombre, zip_file = await obtener_zip_referenciado(ctx)

        try:
            ruta_buscada = (
                ruta.replace("\\", "/").lstrip("./")
            )

            archivo_encontrado = None

            for item in zip_file.infolist():

                ruta_zip = (
                    item.filename.replace("\\", "/").lstrip("./")
                )

                if (
                    ruta_zip == ruta_buscada
                    and not item.is_dir()
                ):
                    archivo_encontrado = item
                    break

            if archivo_encontrado is None:
                await ctx.reply(
                    "No encontré ese archivo en el ZIP."
                )
                return

            if archivo_encontrado.file_size > 100000:
                await ctx.reply(
                    "El archivo supera los 100 KB."
                )
                return

            datos = zip_file.read(archivo_encontrado)

            texto = datos.decode(
                "utf-8",
                errors="replace"
            )

            await ctx.reply(
                f"📄 Archivo: {ruta_buscada}\n"
                f"Proyecto: {nombre}"
            )

            await enviar_texto(ctx, texto[:12000])

        finally:
            zip_file.close()

    except ValueError as error:
        await ctx.reply(str(error))

    except Exception as error:
        print(f"Error leyendo archivo: {error}")
        await ctx.reply("No pude leer el archivo.")


# =====================================
# INICIO DEL BOT
# =====================================

if not DISCORD_TOKEN:
    raise RuntimeError("Falta DISCORD_TOKEN")

if not GEMINI_API_KEY:
    print("ADVERTENCIA: Falta GEMINI_API_KEY")

bot.run(DISCORD_TOKEN)

