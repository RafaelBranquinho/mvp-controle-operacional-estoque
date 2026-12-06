import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.models.database import Base
from app.services.estoque_service import criar_item, registrar_movimentacao


@pytest.fixture()
def db_session():
    engine = create_engine("sqlite:///:memory:", connect_args={"check_same_thread": False})
    Base.metadata.create_all(bind=engine)
    Session = sessionmaker(bind=engine)
    session = Session()
    try:
        yield session
    finally:
        session.close()


def test_cadastro_e_movimentacao_atualiza_saldo(db_session):
    criar_item(db_session, "CB-01", "Couro Bovino Standard", saldo_inicial=10)
    item = registrar_movimentacao(db_session, "CB-01", "ENTRADA", 40)
    assert item.saldo == 50

    item_apos_saida = registrar_movimentacao(db_session, "CB-01", "SAIDA", 15)
    assert item_apos_saida.saldo == 35


def test_bloqueia_saida_maior_que_saldo(db_session):
    criar_item(db_session, "CB-02", "Couro Sintetico", saldo_inicial=5)
    with pytest.raises(ValueError):
        registrar_movimentacao(db_session, "CB-02", "SAIDA", 10)
