
from uuid import UUID

from backend.app.core.database import (
    obtener_conexion,
    inicializar_base_datos,
)
from backend.app.models.audit import AuditStatus


# Reglas permitidas para cambiar el estado de una auditoría.
TRANSICIONES_PERMITIDAS = {
    AuditStatus.PENDING: {AuditStatus.RUNNING},
    AuditStatus.RUNNING: {
        AuditStatus.COMPLETED,
        AuditStatus.FAILED,
    },
    AuditStatus.COMPLETED: set(),
    AuditStatus.FAILED: set(),
}


def validar_transicion(
    estado_actual: AuditStatus,
    nuevo_estado: AuditStatus,
) -> bool:
    """Comprueba si un cambio de estado está permitido."""
    return nuevo_estado in TRANSICIONES_PERMITIDAS[estado_actual]


def actualizar_estado_auditoria(
    audit_id: UUID,
    nuevo_estado: AuditStatus,
) -> AuditStatus:
    """Actualiza el estado de una auditoría en SQLite."""

    inicializar_base_datos()

    with obtener_conexion() as conexion:
        registro = conexion.execute(
            "SELECT status FROM audits WHERE id = ?",
            (str(audit_id),),
        ).fetchone()

        if registro is None:
            raise ValueError("Auditoría no encontrada.")

        estado_actual = AuditStatus(registro["status"])

        if not validar_transicion(estado_actual, nuevo_estado):
            raise ValueError(
                f"Transición no permitida: "
                f"{estado_actual.value} -> {nuevo_estado.value}"
            )

        cursor = conexion.execute(
            """
            UPDATE audits
            SET status = ?
            WHERE id = ? AND status = ?
            """,
            (
                nuevo_estado.value,
                str(audit_id),
                estado_actual.value,
            ),
        )

        if cursor.rowcount != 1:
            raise RuntimeError(
                "El estado cambió durante la actualización."
            )

        conexion.commit()

    return nuevo_estado
