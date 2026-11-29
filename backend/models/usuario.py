from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


class Usuario(BaseModel):
    rut: str = Field(pattern=r"^[0-9]{7,8}-[0-9kK]$")
    nombre: str = Field(min_length=1)
    email: str = Field(pattern=r"^[^@ ]+@[^@ ]+\.[a-z]{2,}$")
    telefono: str = Field(pattern=r"^[0-9]{9}$")
    rol: Literal["cliente", "administrador"]
    fecha_nacimiento: datetime
    activo: bool