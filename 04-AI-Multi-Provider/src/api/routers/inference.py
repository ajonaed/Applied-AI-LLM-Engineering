
from typing import Annotated

from fastapi import APIRouter, Depends, status

from src.aggregator import AsyncAggregator
from ..dependencies import get_clients
from ..schemas import AIInferenceRequest, ProviderResponse

router = APIRouter(prefix="/inference", tags=["inference"])


@router.get("/{request_id}", status_code=status.HTTP_200_OK)
async def get_inference(request_id: int):
    """
    Endpoint to retrieve inference results by request ID.
    Returns a JSON response with the inference results.
    """
    # Placeholder for actual logic to retrieve inference results
    # Replace this with your actual implementation
    inference_results = {
        "request_id": request_id,
        "prompt": "Sample prompt",
        "responses": [
            {
                "provider": "Provider A",
                "response": "Sample response from Provider A",
                "latency_seconds": 0.123,
                "success": True,
                "error": None,
            },
            {
                "provider": "Provider B",
                "response": None,
                "latency_seconds": None,
                "success": False,
                "error": "Error message from Provider B",
            },
        ],
    }

    return JSONResponse(content=inference_results)


@router.post("/", status_code=status.HTTP_200_OK)
async def create_inference(
    prompt: AIInferenceRequest, clients: Annotated[list, Depends(get_clients)]):
    """
    Endpoint to create a new inference request.
    Accepts a prompt and returns the inference results.
    """
    # Placeholder for actual logic to process the inference request
    # Replace this with your actual implementation
    
    aggregator = AsyncAggregator(clients)
    results = await aggregator.aggregate(
        prompt.prompt
    )  # Call the aggregate method with the prompt

    return {"Result": results}
