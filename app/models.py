from pydantic import BaseModel, Field
from typing import List, Dict, Optional

# --- API Request Models ---

class ChatRequest(BaseModel):
    """
    Represents the request body for the /chat endpoint.
    A new session_id will be created if one is not provided.
    """
    message: str
    session_id: Optional[str] = None


# --- Internal Data Structures for Scoring ---

class AssessmentScore(BaseModel):
    """
    Represents the score for a single item in an assessment.
    """
    score: int = 0
    # The question is stored for clarity and potential future use in the UI
    question: str 

class AllScores(BaseModel):
    """
    Holds the scores for all integrated assessments.
    We use a dictionary to map an item identifier (e.g., "phq9_1") to its score object.
    """
    phq9: Dict[str, AssessmentScore] = Field(default_factory=dict)
    gad7: Dict[str, AssessmentScore] = Field(default_factory=dict)
    bdi: Dict[str, AssessmentScore] = Field(default_factory=dict)
    hamd: Dict[str, AssessmentScore] = Field(default_factory=dict)

class SessionState(BaseModel):
    """
    Represents the complete state of a user's session, including
    conversation history and all assessment scores.
    """
    session_id: str
    history: List[Dict[str, str]] = Field(default_factory=list) # e.g., [{"human": "Hi"}, {"ai": "Hello"}]
    scores: AllScores = Field(default_factory=AllScores)


# --- API Response Models ---

class ChatResponse(BaseModel):
    """
    Represents the response body for the /chat endpoint.
    """
    response: str
    session_id: str

class ScoresSummary(BaseModel):
    """
    A summary of the total scores for each assessment.
    """
    phq9_total: int
    gad7_total: int
    bdi_total: int
    hamd_total: int

class ScoreDetailsResponse(BaseModel):
    """
    Represents the detailed response for the /scores endpoint.
    """
    session_id: str
    summary: ScoresSummary
    details: AllScores