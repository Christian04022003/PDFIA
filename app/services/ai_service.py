import os
from openai import OpenAI
from app.schemas import DatosFactura

client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))

def analizar_texto_factura(texto: str) -> DatosFactura:
    completion = client.beta.chat.completions.parse(
        model="gpt-4o-mini",
        messages=[
            {
                "role": "system",
                "content": "Eres un asistente especializado en extraer datos contables de facturas y tickets fiscales."
            },
            {"role": "user", "content": f"Extrae los datos en formato JSON de este texto:\n\n{texto}"}
        ],
        response_format=DatosFactura,
    )
    return completion.choices[0].message.parsed