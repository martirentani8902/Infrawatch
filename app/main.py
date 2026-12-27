from fastapi import FastAPI
from app.inventory.api.routers import server_router

app = FastAPI()

app.include_router(server_router.router, prefix="/api/v1", tags=["Inventory"])

@app.get("/")
def root():
    return {"message" : "Server inventory API"}