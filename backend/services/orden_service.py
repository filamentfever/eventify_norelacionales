from datetime import datetime

from bson import ObjectId

from backend.config.database import db
from backend.models.orden_compra import NuevaOrden

def serializar_orden(documento):
    """Convierte los ObjectId (_id, usuario_id, evento_id) en texto."""
    if documento:
        documento["_id"] = str(documento["_id"])
        documento["usuario_id"] = str(documento["usuario_id"])
        documento["evento_id"] = str(documento["evento_id"])
    return documento


def listar_ordenes():
    """Obtiene todas las órdenes de compra"""
    return [serializar_orden(o) for o in db.ordenes_compra.find()]


def obtener_orden(orden_id: str):
    """Obtiene una orden por su _id. Retorna None si no existe."""
    if not ObjectId.is_valid(orden_id):
        return None
    return serializar_orden(db.ordenes_compra.find_one({"_id": ObjectId(orden_id)}))

def registrar_orden(orden: NuevaOrden) -> dict:
    """Registra una compra pagada y descuenta el stock en una sola transacción.
    Lanza LookupError si no existe el usuario o el evento, y ValueError si no se puede comprar."""
    if not ObjectId.is_valid(orden.usuario_id) or not ObjectId.is_valid(orden.evento_id):
        raise LookupError("usuario_id o evento_id no es un ID válido.")
    usuario_oid = ObjectId(orden.usuario_id)
    evento_oid = ObjectId(orden.evento_id)

    def comprar(session):
        if not db.usuarios.find_one({"_id": usuario_oid, "activo": True}, {"_id": 1}, session=session):
            raise LookupError("Usuario no encontrado o inactivo.")
        evento = db.eventos.find_one({"_id": evento_oid}, session=session)
        if not evento:
            raise LookupError("Evento no encontrado.")
        if evento["estado"] != "programado":
            raise ValueError("Solo se pueden comprar entradas de eventos programados.")

        items, total = [], 0
        for pedido in orden.items:
            ticket = next((t for t in evento["tickets_disponibles"]
                           if t["tipo"] == pedido.tipo_ticket), None)
            if not ticket:
                raise ValueError(f"El evento no tiene tickets de tipo '{pedido.tipo_ticket}'.")

            # Descuento atómico: solo se aplica si queda stock suficiente
            descuento = db.eventos.update_one(
                {"_id": evento_oid,
                 "tickets_disponibles": {"$elemMatch": {
                     "tipo": pedido.tipo_ticket,
                     "stock_disponible": {"$gte": pedido.cantidad}}}},
                {"$inc": {"tickets_disponibles.$.stock_disponible": -pedido.cantidad}},
                session=session
            )
            if descuento.modified_count == 0:
                raise ValueError(f"Stock insuficiente para '{pedido.tipo_ticket}'.")

            # El precio sale de la base, no de lo que envíe el cliente
            items.append({"tipo_ticket": pedido.tipo_ticket,
                          "cantidad": pedido.cantidad,
                          "precio_unitario": ticket["precio"]})
            total += ticket["precio"] * pedido.cantidad

        resultado = db.ordenes_compra.insert_one({
            "usuario_id": usuario_oid,
            "evento_id": evento_oid,
            "fecha_compra": datetime.now(),
            "estado": "pagada",
            "confirmado": True,
            "items": items,
            "total": total
        }, session=session)
        return {"mensaje": "Compra registrada", "id": str(resultado.inserted_id), "total": total}

    with db.client.start_session() as session:
        return session.with_transaction(comprar)