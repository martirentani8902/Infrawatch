from fastapi import Request
from app.inventory.service import ServerService

def get_inventory(request: Request) -> ServerService:
    return request.app.state.servers_service
