import io
from pypdf import PdfReader
from pdf2image import convert_from_bytes
import pytesseract

def extraer_texto_pdf(file_bytes: bytes) -> str:
    # 1. Intentar extracción directa si el PDF tiene texto embebido
    reader = PdfReader(io.BytesIO(file_bytes))
    texto = ""
    for page in reader.pages:
        t = page.extract_text()
        if t:
            texto += t + "\n"

    # 2. Si viene escaneado (sin texto detectado), aplicar OCR
    if not texto.strip():
        images = convert_from_bytes(file_bytes)
        for image in images:
            texto += pytesseract.image_to_string(image, lang="spa+eng") + "\n"

    return texto.strip()