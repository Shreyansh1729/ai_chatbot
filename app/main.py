import uuid
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from .models import (
    ChatRequest, 
    ChatResponse, 
    SessionState, 
    ScoreDetailsResponse, 
    ScoresSummary,
    AllScores
)
from .assessment_data import initialize_scores
# Import both of our services
from .services import ai_services, scoring_service 

# --- Application State ---
SESSION_STORE: dict[str, SessionState] = {}


# --- FastAPI App Initialization ---
app = FastAPI(
    title="Empathetic AI Companion API",
    description="API for the empathetic AI mental health companion, integrating PHQ-9, GAD-7, BDI, and HAM-D.",
    version="1.0.0",
)

# CORS Middleware
origins = ["http://localhost", "http://localhost:3000"]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# --- Helper Functions ---
def get_or_create_session(session_id: str | None) -> SessionState:
    if session_id and session_id in SESSION_STORE:
        return SESSION_STORE[session_id]
    
    new_session_id = str(uuid.uuid4())
    initial_scores = initialize_scores() 
    session = SessionState(session_id=new_session_id, scores=initial_scores)
    SESSION_STORE[new_session_id] = session
    return session


# --- API Endpoints ---

@app.get("/", tags=["Root"])
def read_root():
    return {"status": "API is running."}


@app.post("/chat", response_model=ChatResponse, tags=["Chat"])
async def handle_chat(request: ChatRequest):
    """
    Main endpoint to handle the conversation.
    It now first calls the scoring engine and then the empathetic response generator.
    """
    session = get_or_create_session(request.session_id)
    user_message = request.message

    # --- SCORING ENGINE CALL (STEP 1) ---
    # Analyze the user's message and update the session state with any new scores.
    # The session object is modified in place.
    session = await scoring_service.analyze_and_score_message(session, user_message)
    
    # --- EMPATHETIC RESPONSE GENERATION (STEP 2) ---
    # Generate the conversational response based on the same user message.
    ai_response = await ai_services.generate_empathetic_response(session, user_message)

    # Add user message and AI response to history
    session.history.append({"human": user_message})
    session.history.append({"ai": ai_response})

    # Update the session in our store
    SESSION_STORE[session.session_id] = session

    return ChatResponse(response=ai_response, session_id=session.session_id)


@app.get("/scores/{session_id}", response_model=ScoreDetailsResponse, tags=["Scores"])
def get_scores(session_id: str):
    if session_id not in SESSION_STORE:
        raise HTTPException(status_code=404, detail="Session not found")

    session = SESSION_STORE[session_id]
    scores = session.scores
    
    summary = ScoresSummary(
        phq9_total=sum(item.score for item in scores.phq9.values()),
        gad7_total=sum(item.score for item in scores.gad7.values()),
        bdi_total=sum(item.score for item in scores.bdi.values()),
        hamd_total=sum(item.score for item in scores.hamd.values())
    )

    return ScoreDetailsResponse(
        session_id=session_id,
        summary=summary,
        details=scores
    )