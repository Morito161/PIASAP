import sqlite3
from uuid import uuid4

import pytest

from backend.app.core import database
from backend.app.models.audit import AuditStatus
from backend.app.services.audit_service import (
    validar_transicion,
    actualizar_estado_auditoria,
)


# ============================================================
# PRUEBAS 1-7: VALIDACIÓN DE TRANSICIONES DE ESTADO
# ============================================================

@pytest.mark.parametrize(
    "estado_actual,nuevo_estado,esperado",
    [
        (AuditStatus.PENDING, AuditStatus.RUNNING, True),
        (AuditStatus.PENDING, AuditStatus.COMPLETED, False),
        (AuditStatus.PENDING, AuditStatus.FAILED, False),
        (AuditStatus.RUNNING, AuditStatus.COMPLETED, True),
        (AuditStatus.RUNNING, AuditStatus.FAILED, True),
        (AuditStatus.COMPLETED, AuditStatus.RUNNING, False),
        (AuditStatus.FAILED, AuditStatus.RUNNING, False),
    ],
)
def test_validar_transicion(estado_actual, nuevo_estado, esperado):
    assert validar_transicion(estado_actual, nuevo_estado) is esperado


# ============================================================
# CONFIGURACIÓN: BASE DE DATOS TEMPORAL
# ============================================================

@pytest.fixture
def base_datos_temporal(tmp_path, monkeypatch):
    """
    Crea una base SQLite temporal para cada prueba.

    No modifica backend/data/piasap.db.
    """

    ruta_temporal = tmp_path / "piasap_test.db"

    monkeypatch.setattr(
        database,
        "DATABASE_PATH",
        ruta_temporal,
    )

    database.inicializar_base_datos()

    return ruta_temporal


def crear_auditoria_prueba():
    """Inserta una auditoría de prueba en SQLite."""

    audit_id = uuid4()

    with database.obtener_conexion() as conexion:
        conexion.execute(
            """
            INSERT INTO audits (
                id,
                project_name,
                target,
                status,
                created_at
            )
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                str(audit_id),
                "PIASAP - Prueba automatizada",
                "repositorio-local-autorizado",
                AuditStatus.PENDING.value,
                "2026-12-13T00:00:00+00:00",
            ),
        )
        conexion.commit()

    return audit_id


# ============================================================
# PRUEBA 8: ACTUALIZAR ESTADO EN SQLITE
# ============================================================

def test_actualizar_estado_en_sqlite(base_datos_temporal):
    audit_id = crear_auditoria_prueba()

    resultado = actualizar_estado_auditoria(
        audit_id,
        AuditStatus.RUNNING,
    )

    assert resultado == AuditStatus.RUNNING

    with sqlite3.connect(base_datos_temporal) as conexion:
        registro = conexion.execute(
            "SELECT status FROM audits WHERE id = ?",
            (str(audit_id),),
        ).fetchone()

    assert registro is not None
    assert registro[0] == AuditStatus.RUNNING.value


# ============================================================
# PRUEBA 9: BLOQUEAR TRANSICIÓN NO PERMITIDA
# ============================================================

def test_bloquear_transicion_invalida(base_datos_temporal):
    audit_id = crear_auditoria_prueba()

    with pytest.raises(
        ValueError,
        match="Transición no permitida",
    ):
        actualizar_estado_auditoria(
            audit_id,
            AuditStatus.COMPLETED,
        )

    with sqlite3.connect(base_datos_temporal) as conexion:
        registro = conexion.execute(
            "SELECT status FROM audits WHERE id = ?",
            (str(audit_id),),
        ).fetchone()

    assert registro is not None
    assert registro[0] == AuditStatus.PENDING.value


# ============================================================
# PRUEBA 10: AUDITORÍA INEXISTENTE
# ============================================================

def test_auditoria_inexistente(base_datos_temporal):
    audit_id = uuid4()

    with pytest.raises(
        ValueError,
        match="Auditoría no encontrada",
    ):
        actualizar_estado_auditoria(
            audit_id,
            AuditStatus.RUNNING,
        )


# ============================================================
# PRUEBA 11: CICLO COMPLETO DE AUDITORÍA
# ============================================================

def test_ciclo_completo_auditoria(base_datos_temporal):
    audit_id = crear_auditoria_prueba()

    actualizar_estado_auditoria(
        audit_id,
        AuditStatus.RUNNING,
    )

    actualizar_estado_auditoria(
        audit_id,
        AuditStatus.COMPLETED,
    )

    with sqlite3.connect(base_datos_temporal) as conexion:
        registro = conexion.execute(
            "SELECT status FROM audits WHERE id = ?",
            (str(audit_id),),
        ).fetchone()

    assert registro is not None
    assert registro[0] == AuditStatus.COMPLETED.value