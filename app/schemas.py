from pydantic import BaseModel
from typing import List, Optional

class ItemFactura(BaseModel):
    descripcion: str
    cantidad: float
    precio_unitario: float
    importe: float

class DatosFactura(BaseModel):
    proveedor: str
    rfc_proveedor: Optional[str] = None
    receptor: Optional[str] = None
    rfc_receptor: Optional[str] = None
    fecha: str
    folio: Optional[str] = None
    subtotal: float
    iva: float
    total: float
    items: List[ItemFactura]