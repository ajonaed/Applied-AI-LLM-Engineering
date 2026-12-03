from pydantic import BaseModel, Field


class AIInferenceRequest(BaseModel):
    """
    Schema for AI inference request
    """

    prompt: str = Field(
        min_length=3, max_length=500, description="The prompt to send to the AI model"
    )


class ProviderResponse(BaseModel):
    provider: str
    response: str | None = None
    latency_seconds: float | None = None
    success: bool
    error: str | None = None


class AIInferenceResponse(BaseModel):
    """
    Schema for AI inference response
    """

    request_id: int
    prompt: str
    responses: list[ProviderResponse]
    