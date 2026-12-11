from fastapi import FastAPI
from backend.app.api.audits import router as audits_router

app = FastAPI(title="PIASAP API", version="0.1.0")
app.include_router(audits_router)

@app.get("/")
def inicio():
    return {"mensaje": "PIASAP funcionando correctamente"}

@app.get("/api/health")
def health():
    return {"status": "ok"}