from fastapi import FastAPI
from app.api.routes import router
from app.models.database import Base, engine

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Sistema de Automacao e Controle Operacional - MVP")
app.include_router(router)


@app.get("/health")
def health_check():
    return {"status": "ok"}
