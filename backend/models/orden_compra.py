from datetime import datetime
from pydantic import BaseModel, Field


class ItemOrden(BaseModel):
    tipo_ticket: str
    cantidad: int
    precio_unitario: float


class OrdenCompra(BaseModel):
    usuario_id: str
    evento_id: str
    fecha_compra: datetime
    estado: str
    confirmado: bool
    items: list[ItemOrden]
    total: float

class ItemNuevo(BaseModel):
    tipo_ticket: str
    cantidad: int = Field(ge=1)


class NuevaOrden(BaseModel):
    usuario_id: str
    evento_id: str
    items: list[ItemNuevo] = Field(min_length=1)