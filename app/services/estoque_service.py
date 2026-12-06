from sqlalchemy.orm import Session
from app.models.estoque import Item, Movimentacao


def criar_item(db: Session, codigo: str, descricao: str, saldo_inicial: int = 0) -> Item:
    if saldo_inicial < 0:
        raise ValueError("O saldo inicial nao pode ser negativo.")

    existente = db.query(Item).filter(Item.codigo == codigo).first()
    if existente:
        raise ValueError("Ja existe um item cadastrado com este codigo.")

    item = Item(codigo=codigo.strip(), descricao=descricao.strip(), saldo=saldo_inicial)
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


def registrar_movimentacao(db: Session, codigo: str, tipo: str, quantidade: int) -> Item:
    tipo_normalizado = tipo.strip().upper()
    if tipo_normalizado not in ("ENTRADA", "SAIDA"):
        raise ValueError("Tipo de movimentacao invalido. Use ENTRADA ou SAIDA.")
    if quantidade <= 0:
        raise ValueError("A quantidade deve ser maior que zero.")

    item = db.query(Item).filter(Item.codigo == codigo.strip()).first()
    if not item:
        raise ValueError("Item nao encontrado para movimentacao.")

    if tipo_normalizado == "ENTRADA":
        item.saldo += quantidade
    else:
        if item.saldo < quantidade:
            raise ValueError("Saldo insuficiente para registrar a saida.")
        item.saldo -= quantidade

    movimentacao = Movimentacao(item_id=item.id, tipo=tipo_normalizado, quantidade=quantidade)
    db.add(movimentacao)
    db.commit()
    db.refresh(item)
    return item
