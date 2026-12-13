
from uuid import UUID
from fastapi import APIRouter, HTTPException


from backend.app.core.database import (
    obtener_conexion,
    inicializar_base_datos,
)
from backend.app.models.audit import Audit, AuditCreate

router = APIRouter(prefix="/api/audits", tags=["Auditorías"])


@router.post("/", response_model=Audit, status_code=201)
def create_audit(data: AuditCreate):
    if not data.authorization_confirmed:
        raise HTTPException(
            status_code=403,
            detail="Debes confirmar que tienes autorización para auditar."
        )

    audit = Audit(
        project_name=data.project_name,
        target=data.target
    )

    inicializar_base_datos()

    with obtener_conexion() as conexion:
        conexion.execute(
            """
            INSERT INTO audits (
                id, project_name, target, status, created_at
            )
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                str(audit.id),
                audit.project_name,
                audit.target,
                audit.status.value,
                audit.created_at.isoformat()
            )
        )
        conexion.commit()

    return audit


@router.get("/", response_model=list[Audit])
def list_audits():
    inicializar_base_datos()

    with obtener_conexion() as conexion:
        registros = conexion.execute(
            """
            SELECT id, project_name, target, status, created_at
            FROM audits
            ORDER BY created_at DESC
            """
        ).fetchall()

    return [Audit.model_validate(dict(registro)) for registro in registros]


@router.get("/{audit_id}", response_model=Audit)
def get_audit(audit_id: UUID):
    inicializar_base_datos()

    with obtener_conexion() as conexion:
        registro = conexion.execute(
            """
            SELECT id, project_name, target, status, created_at
            FROM audits
            WHERE id = ?
            """,
            (str(audit_id),)
        ).fetchone()

    if registro is None:
        raise HTTPException(
            status_code=404,
            detail="Auditoría no encontrada."
        )

    return Audit.model_validate(dict(registro))
