import os
import io
import json
import httpx
from fastapi import FastAPI, UploadFile, File, HTTPException
from pypdf import PdfReader
from pdf2image import convert_from_bytes
import pytesseract

app = FastAPI(title="Lector de PDF con Ollama Local")

def extract_text_from_pdf(pdf_bytes: bytes) -> str:
    text = ""
    # 1. Intentar lectura de texto digital
    try:
        reader = PdfReader(io.BytesIO(pdf_bytes))
        for page in reader.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + "\n"
    except Exception:
        pass

    # 2. Si no hay texto, usar OCR
    if not text.strip():
        images = convert_from_bytes(pdf_bytes)
        for image in images:
            text += pytesseract.image_to_string(image, lang='spa') + "\n"

    return text.strip()

@app.post("/analizar-pdf")
async def analizar_pdf(file: UploadFile = File(...)):
    if not file.filename.endswith('.pdf'):
        raise HTTPException(status_code=400, detail="El archivo debe ser un PDF")

    try:
        content = await file.read()
        extracted_text = extract_text_from_pdf(content)

        if not extracted_text:
            raise HTTPException(status_code=422, detail="No se pudo extraer texto del archivo PDF")

        prompt = f"""
Extrae la información relevante del siguiente texto de documento/factura y devuelve EXCLUSIVAMENTE un objeto JSON válido con este formato:
{{
  "emisor": "Nombre de la empresa o emisor",
  "rfc_emisor": "RFC o NIF del emisor",
  "receptor": "Nombre del cliente",
  "rfc_receptor": "RFC o NIF del cliente",
  "folio": "Número de folio o factura",
  "fecha": "YYYY-MM-DD",
  "subtotal": 0.00,
  "impuestos": 0.00,
  "total": 0.00,
  "moneda": "MXN/USD"
}}

Texto extraído:
{extracted_text}
"""

        # Petición HTTP usando exclusivamente httpx
        async with httpx.AsyncClient(timeout=120.0) as client:
            response = await client.post(
                "http://host.docker.internal:11434/api/generate",
                json={
                    "model": "qwen2.5:3b",
                    "prompt": prompt,
                    "format": "json",
                    "stream": False
                }
            )

        if response.status_code != 200:
            raise HTTPException(status_code=500, detail=f"Error en Ollama: {response.text}")

        res_data = response.json()
        datos_json = json.loads(res_data.get("response", "{}"))

        return {
            "status": "success",
            "data": datos_json
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error procesando el documento: {str(e)}")