# pylint: disable=fixme

from typing import Annotated

from fastapi import APIRouter, Depends, status, Request

from src.aggregator import AsyncAggregator
from ..dependencies import get_clients
from ..schemas import AIInferenceRequest, AIInferenceResponse

router = APIRouter(prefix="/inference", tags=["inference"])

@router.post("", status_code=status.HTTP_200_OK, response_model=AIInferenceResponse)
async def create_inference(
    prompt: AIInferenceRequest, clients: Annotated[list, Depends(get_clients)], request: Request):
    """
    Endpoint to create a new inference request.
    Accepts a prompt and returns the inference results.
    """
    aggregator = AsyncAggregator(clients)
    results = await aggregator.aggregate(
        prompt.prompt
    )  
    history = request.app.state.request_history
    req_id = _get_request_id(history)
    history[req_id] = AIInferenceResponse(request_id=req_id, prompt=prompt.prompt, responses=results)
        

    return history[req_id]

def _get_request_id(history) -> int:
    """
    Generate a unique request ID.
    Returns an integer representing the request ID.
    """
    # Placeholder for actual logic to generate a unique request ID
    # Replace this with your actual implementation
    
    if not history:
        return 1
    return max(history.keys()) + 1