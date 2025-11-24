from pytubefix import YouTube
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.pagesizes import letter
import whisper
import os
import regex as re

# Crear carpetas necesarias
if not os.path.exists("pdfs"):
    os.makedirs("pdfs")

# DESCARGAR AUDIO

def descargar(url, output_folder="mp3"):
    yt = YouTube(url)

    # Filtrar solo audio
    audio_stream = yt.streams.filter(only_audio=True).first()

    # Crear carpeta si no existe
    if not os.path.exists(output_folder):
        os.makedirs(output_folder)

    print("Descargando audio...")
    file_path = audio_stream.download(output_path=output_folder)

    # Convertir a .mp3
    base, ext = os.path.splitext(file_path)
    mp3_path = base + '.mp3'
    print("Convirtiendo a mp3...")

    os.system(f'ffmpeg -i "{file_path}" -vn "{mp3_path}" -loglevel quiet')

    # Borrar archivo original
    os.remove(file_path)

    return mp3_path

# TRANSCRIBIR AUDIO

def transcribir(mp3_path):
    model = whisper.load_model("base")

    print("Transcribiendo audio...")

    result = model.transcribe(mp3_path, language='en')

    # Extraer título desde el path
    titulo = re.search(r'\\([^\\]+)$', mp3_path)
    titulo = titulo.group(1)

    # Guardar texto en carpeta text/
    text_path = os.path.join("text", titulo + '.txt')

    with open(text_path, 'w', encoding='utf-8') as f:
        f.write(result['text'])

    return text_path


# GENERAR PDF

def generar_pdf(text_path):
    # Leer contenido
    with open(text_path, 'r', encoding='utf-8') as f:
        contenido = f.read()

    # Obtener título del archivo
    titulo_sin_ext = text_path.replace('.txt', '')
    titulo_match = re.search(r'\\([^\\]+)$', titulo_sin_ext)
    titulo = titulo_match.group(1) if titulo_match else "Transcripción"

    # Ruta final del PDF
    pdf_path = os.path.join("pdfs", titulo + '.pdf')

    # Construcción PDF
    doc = SimpleDocTemplate(pdf_path, pagesize=letter)
    styles = getSampleStyleSheet()
    story = []

    # Añadir título
    story.append(Paragraph(titulo, styles['Title']))

    # Separar contenido en oraciones
    oraciones = contenido.split(".")
    buffer = []

    for i, oracion in enumerate(oraciones, start=1):
        oracion = oracion.strip()
        if oracion:
            buffer.append(oracion + ".")

        # Cada 3 oraciones, agregar un párrafo
        if i % 3 == 0:
            parrafo = " ".join(buffer)
            story.append(Paragraph(parrafo, styles['Normal']))
            story.append(Spacer(1, 12))
            buffer = []

    # Si quedaron oraciones sueltas
    if buffer:
        parrafo = " ".join(buffer)
        story.append(Paragraph(parrafo, styles['Normal']))
        story.append(Spacer(1, 12))

    print("Generando PDF...")
    doc.build(story)

    return pdf_path

#  MAIN

def main(url):
    mp3_file = descargar(url)
    text_file = transcribir(mp3_file)
    generar_pdf(text_file)

main("https://www.youtube.com/watch?v=kItstWTIpK4")

