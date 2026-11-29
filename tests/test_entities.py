import datetime

import pytest
from sqlalchemy.exc import IntegrityError

from storage.entities import Document, Plan, User


def new_user(email="prueba@test.local", nif="12345678Z"):
    return User(
        name="Ana",
        surname_1="García",
        nif=nif,
        birthdate=datetime.date(1990, 5, 17),
        email=email,
        password_hash="hash-de-prueba",
    )


def test_create_user_with_defaults(db):
    user = new_user()
    db.add(user)
    db.flush()  # manda el INSERT sin hacer commit

    assert user.id is not None
    assert user.status == "active"
    assert user.email_verified is False


def test_duplicate_email_is_rejected(db):
    db.add(new_user(nif="11111111H"))
    db.flush()

    db.add(new_user(nif="22222222J"))
    with pytest.raises(IntegrityError):
        db.flush()


def test_user_with_plan(db):
    plan = Plan(name="plan-de-prueba", max_drafts=3, max_sessions_per_day=10, history_retention_days=30)
    db.add(plan)
    db.flush()

    user = new_user()
    user.plan_id = plan.id
    db.add(user)
    db.flush()

    assert user.plan_id == plan.id


@pytest.mark.parametrize("with_metadata", [False, True])
def test_document_metadata_is_persisted(db, with_metadata):
    user = new_user()
    db.add(user)
    db.flush()

    metadata = {
        "file_path": "data/boe.pdf",
        "fecha_boe": "2026-11-29",
        "tipo": "Resolucion",
        "tamaño": "1024",
        "estado": "Procesado",
    } if with_metadata else {}
    document = Document(
        user_id=user.id, file_name="boe.pdf", file_content=b"contenido", **metadata
    )
    db.add(document)
    db.flush()
    db.refresh(document)

    assert document.file_content == b"contenido"
    assert document.file_path == metadata.get("file_path")
    assert document.fecha_boe == metadata.get("fecha_boe")
    assert document.tipo == metadata.get("tipo", "BOE")
    assert document.tamaño == metadata.get("tamaño", "Desconocido")
    assert document.estado == metadata.get("estado", "Pendiente")
