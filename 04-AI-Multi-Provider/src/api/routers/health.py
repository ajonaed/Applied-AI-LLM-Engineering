from typing import Annotated
from fastapi import APIRouter, status, Depends, HTTPException

from ..dependencies import get_clients

router = APIRouter()


@router.get("/health", status_code=status.HTTP_200_OK)
async def health_check():
    """
    Health check endpoint to verify the API is running.
    Returns a JSON response indicating the service status.
    """
    return {"status": "ok"}

@router.get('/providers', status_code=status.HTTP_200_OK)
async def get_providers(clients: Annotated[list, Depends(get_clients)]):
    """
    Endpoint to retrieve the list of available AI providers.
    Returns a JSON response containing the names of the providers.
    """

    provider_names = [{'Name': client.name, 'Status': client.status} for client in clients]
    if not provider_names:
        return {
        "Providers": []
        }
    return {"Providers": provider_names}