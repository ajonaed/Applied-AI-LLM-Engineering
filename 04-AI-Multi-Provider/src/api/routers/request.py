from typing import Annotated

from fastapi import APIRouter, Depends, status, Request, Query

from src.aggregator import AsyncAggregator
from ..dependencies import get_clients, get_request_or_404
from ..schemas import AIInferenceRequest, AIInferenceResponse

router = APIRouter(prefix="/requests", tags=["requests"])


@router.get("", status_code=status.HTTP_200_OK)
async def list_requests(limit: int = Query(default=10, gt=0, le=50) , request: Request = None):
    history = request.app.state.request_history
    res = []
    for req_id, req in history.items():
        res.append(req)
        if len(res) >= limit:
            break
    return res

@router.get("/{request_id}", status_code=status.HTTP_200_OK)
async def get_inference(request: Annotated[AIInferenceResponse, Depends(get_request_or_404)]):
    """
    Endpoint to retrieve an inference request by its ID.
    Returns the inference results for the given request ID.
    """
    return request

@router.get('/status/{status}', status_code=status.HTTP_200_OK)
async def get_requests_by_status(status: bool, request: Request):
    """
    Endpoint to retrieve inference requests by their status.
    Returns a list of inference requests that match the given status.
    """
    history = request.app.state.request_history
    # filtered_requests = [req for req in history.values() if req.success == status]
    res = []
    for req_id, req in history.items():
        temp = req.responses
        for r in temp:
            if r.success == status:
                res.append({req_id: r})
    var = f'Requests with Status {status}'
    return {var: res}