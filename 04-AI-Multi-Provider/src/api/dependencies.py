from typing import Annotated
from fastapi import Path, HTTPException
from fastapi import Request

def get_clients(request: Request):
    return request.app.state.clients

def get_request_history(request: Request):
    return request.app.state.request_history


def get_request_or_404(request_id: Annotated[int, Path(gt=0)], request: Request):
    history = request.app.state.request_history
    if request_id not in history:
        raise HTTPException(status_code=404, detail="Request not found")
    return history[request_id]