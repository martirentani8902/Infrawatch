from fastapi import FastAPI
from app.inventory.api.routers import server_router
from app.monitoring.api.routers import metrics_router

app = FastAPI()

app.include_router(server_router.router, prefix="/api/v1", tags=["Inventory"])
app.include_router(metrics_router.router, prefix="/api/v1", tags=["Monitoring"])

@app.get("/")
def root():
    return {"message" : "Server inventory API"}