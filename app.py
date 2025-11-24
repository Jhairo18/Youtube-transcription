import streamlit as st
from main import mp3, transcribir, generar_pdf
st.title("YouTube to PDF Transcription")
url = st.text_input("Enter YouTube Video URL:")
if st.button("Procesar"):
    if url.strip() == "":
        st.error("❌ Debes ingresar una URL.")
    else:
        with st.spinner("Procesando…"):
            mp3_file = mp3(url)
            text_file = transcribir(mp3_file)
            pdf_file = generar_pdf(text_file)

        st.success("✔ PDF generado")

        st.download_button(
            label="📥 Descargar PDF",
            data=open(pdf_file, "rb").read(),
            file_name=pdf_file.split("\\")[-1],
            mime="application/pdf"
        )