from pytubefix import YouTube
from reportlab.platypus import SimpleDocTemplate, Paragraph
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.pagesizes import letter
from reportlab.platypus import Spacer
import whisper
import os
import regex as re

if not os.path.exists("pdfs"):
    os.makedirs("pdfs")
if not os.path.exists("mp3"):
    os.makedirs("mp3")

def descargar(url,output_folder="mp3"):
    yt = YouTube(url)
    # Filtra los streams para obtener solo el audio
    audio_stream = yt.streams.filter(only_audio=True).first()
    if not os.path.exists(output_folder):
        os.makedirs(output_folder)
    print("Descargando audio...")
    file_path = audio_stream.download(output_path=output_folder)
    base, ext = os.path.splitext(file_path)
    mp3_path = base + '.mp3'

    print("Convirtiendo a mp3...")
    # Usa ffmpeg para convertir a mp3
    os.system(f'ffmpeg -i "{file_path}" -vn "{mp3_path}" -loglevel quiet')
    os.remove(file_path)  # Elimina el archivo original
    return mp3_path

def transcribir(mp3_path):
    model = whisper.load_model("base")
    print("Transcribiendo audio...")
    result = model.transcribe(mp3_path, language='en')
    text_path = mp3_path.replace('.mp3', '.txt')
    with open(text_path, 'w', encoding='utf-8') as f:
        f.write(result['text'])
    return text_path

def generar_pdf(text_path):
    with open(text_path, 'r', encoding='utf-8') as f:
        contenido = f.read()
    titulo = text_path.replace('.txt', '')
    titulo = re.search(r'\\([^\\]+)$', titulo)
    titulo = titulo.group(1) if titulo else "Transcripción"
    # Definiendo el path del PDF
    pdf_name = titulo + '.pdf'
    pdf_path = os.path.join("pdfs", pdf_name)

    doc = SimpleDocTemplate(pdf_path, pagesize=letter)
    styles = getSampleStyleSheet()
    story = []
    oraciones = contenido.split(".")
    buffer = []
    story.append(Paragraph(titulo, styles['Title']))
    for i, oracion in enumerate(oraciones, start=1):
        oracion = oracion.strip()
        if oracion:
            buffer.append(oracion + ".")
        if i%3 == 0:
            parrafo = " ".join(buffer)
            story.append(Paragraph(parrafo, styles['Normal']))
            story.append(Spacer(1, 12))
            buffer = []
    if buffer:
        parrafo = " ".join(buffer)
        story.append(Paragraph(parrafo, styles['Normal']))
        story.append(Spacer(1, 12))
    doc.build(story)
    print("Generando PDF...")
    return pdf_path
    
def main(url):
    mp3_file = descargar(url)
    text_file = transcribir(mp3_file)
    generar_pdf(text_file)

main("https://www.youtube.com/watch?v=kItstWTIpK4")

# mp3_file = descargar("https://www.youtube.com/watch?v=xjir-4wbx4o&list=WL&index=4")
# transcribir(mp3_file)