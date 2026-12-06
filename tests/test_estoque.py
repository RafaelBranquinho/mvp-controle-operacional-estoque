import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.api.routes import get_db
from app.main import app
from app.models.database import Base
from app.services.estoque_service import criar_item, registrar_movimentacao


@pytest.fixture()
def db_session():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=engine)
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()


@pytest.fixture()
def client(db_session):
    def override_get_db():
        try:
            yield db_session
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


# --- Testes Unitarios (Camada de Servico) ---

def test_unitario_cadastro_e_movimentacao_atualiza_saldo(db_session):
    criar_item(db_session, "CB-01", "Couro Bovino Standard", saldo_inicial=10)
    item = registrar_movimentacao(db_session, "CB-01", "ENTRADA", 40)
    assert item.saldo == 50

    item_apos_saida = registrar_movimentacao(db_session, "CB-01", "SAIDA", 15)
    assert item_apos_saida.saldo == 35


def test_unitario_bloqueia_saida_maior_que_saldo(db_session):
    criar_item(db_session, "CB-02", "Couro Sintetico", saldo_inicial=5)
    with pytest.raises(ValueError):
        registrar_movimentacao(db_session, "CB-02", "SAIDA", 10)


def test_unitario_bloqueia_codigo_duplicado_e_saldo_negativo(db_session):
    with pytest.raises(ValueError):
        criar_item(db_session, "CB-03", "Item Invalido", saldo_inicial=-1)

    criar_item(db_session, "CB-03", "Item Valido", saldo_inicial=0)
    with pytest.raises(ValueError):
        criar_item(db_session, "CB-03", "Item Duplicado", saldo_inicial=5)


# --- Testes de Integracao (Endpoints FastAPI + Banco SQLite) ---

def test_integracao_fluxo_completo_api(client):
    res_health = client.get("/health")
    assert res_health.status_code == 200
    assert res_health.json() == {"status": "ok"}

    res_create = client.post(
        "/api/v1/itens",
        json={"codigo": "EX-10", "descricao": "Couro Exotico", "saldo_inicial": 20},
    )
    assert res_create.status_code == 201
    assert res_create.json()["saldo"] == 20

    res_mov = client.post(
        "/api/v1/movimentacoes",
        json={"codigo": "EX-10", "tipo": "SAIDA", "quantidade": 8},
    )
    assert res_mov.status_code == 201
    assert res_mov.json()["saldo_atual"] == 12

    res_list = client.get("/api/v1/itens")
    assert res_list.status_code == 200
    assert len(res_list.json()) == 1


def test_integracao_api_rejeita_saida_sem_saldo(client):
    client.post(
        "/api/v1/itens",
        json={"codigo": "EX-11", "descricao": "Lote Restrito", "saldo_inicial": 2},
    )
    res_erro = client.post(
        "/api/v1/movimentacoes",
        json={"codigo": "EX-11", "tipo": "SAIDA", "quantidade": 9},
    )
    assert res_erro.status_code == 400
