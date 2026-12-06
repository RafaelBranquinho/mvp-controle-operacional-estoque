from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from app.models.database import SessionLocal
from app.models.estoque import Item
from app.services.estoque_service import criar_item, registrar_movimentacao

router = APIRouter(prefix="/api/v1", tags=["Estoque"])


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


class ItemCreate(BaseModel):
    codigo: str = Field(..., min_length=2, max_length=20)
    descricao: str = Field(..., min_length=2, max_length=120)
    saldo_inicial: int = Field(default=0, ge=0)


class MovimentacaoCreate(BaseModel):
    codigo: str = Field(..., min_length=2, max_length=20)
    tipo: str = Field(..., pattern="^(ENTRADA|SAIDA)$")
    quantidade: int = Field(..., gt=0)


@router.post("/itens", status_code=status.HTTP_201_CREATED)
def post_item(payload: ItemCreate, db: Session = Depends(get_db)):
    try:
        item = criar_item(db, payload.codigo, payload.descricao, payload.saldo_inicial)
        return {"id": item.id, "codigo": item.codigo, "descricao": item.descricao, "saldo": item.saldo}
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc))


@router.post("/movimentacoes", status_code=status.HTTP_201_CREATED)
def post_movimentacao(payload: MovimentacaoCreate, db: Session = Depends(get_db)):
    try:
        item = registrar_movimentacao(db, payload.codigo, payload.tipo, payload.quantidade)
        return {"codigo": item.codigo, "descricao": item.descricao, "saldo_atual": item.saldo}
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc))


@router.get("/itens")
def listar_itens(db: Session = Depends(get_db)):
    itens = db.query(Item).all()
    return [{"id": i.id, "codigo": i.codigo, "descricao": i.descricao, "saldo": i.saldo} for i in itens]
