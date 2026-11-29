from fastapi import APIRouter, HTTPException

from backend.models.orden_compra import NuevaOrden
from backend.services.orden_service import listar_ordenes, obtener_orden, registrar_orden

router = APIRouter(
    prefix="/api/v1/ordenes",
    tags=["Órdenes de compra"]
)


@router.get("/")
def obtener_ordenes():
    return listar_ordenes()


@router.get("/{orden_id}")
def filtro_por_id(orden_id: str):
    resultado = obtener_orden(orden_id)
    if not resultado:
        raise HTTPException(
            status_code=404,
            detail="Orden no encontrada"
        )
    return resultado

@router.post("/", status_code=201)
def crear_orden(orden: NuevaOrden):
    try:
        return registrar_orden(orden)
    except LookupError as error:
        raise HTTPException(status_code=404, detail=str(error))
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))