import json
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from pydantic import BaseModel, Field
from typing import List, Optional

from ..models import SessionState, AssessmentScore

# --- Pydantic model for the LLM's structured output ---
# This tells the LLM EXACTLY what format its response should be in.
class ScoringOutput(BaseModel):
    item_id: Optional[str] = Field(description="The unique ID of the assessment item that best matches the user's message (e.g., 'phq9_4'). If no item matches, this MUST be 'none'.")
    score: int = Field(description="The score from 0 to 3 based on the user's description. 0: Not at all. 1: Several days. 2: More than half the days. 3: Nearly every day. If item_id is 'none', this must be 0.")
    reasoning: str = Field(description="A brief justification for why the item was chosen and scored.")

# --- LLM and Parser Initialization ---

# We use a more powerful model like Gemini 1.5 Pro for this analytical task.
# A higher temperature allows for more nuanced interpretation.
scoring_llm = ChatGoogleGenerativeAI(model="gemini-1.5-pro-latest", temperature=0.5)

# Create a parser that will automatically convert the LLM's JSON string into our Pydantic object
parser = JsonOutputParser(pydantic_object=ScoringOutput)

# --- Prompt Engineering for Scoring ---

SCORING_PROMPT_TEMPLATE = """
You are an expert psychological assessment assistant. Your task is to analyze a user's message and score it against a list of clinical assessment items.
You must only choose ONE item from the list that is the MOST RELEVANT to the user's message.

**User's Message:**
"{user_input}"

**Recent Conversation History (for context):**
{history}

**List of Unscored Assessment Items:**
{unscored_items}

Carefully review the user's message in the context of the conversation. Compare it to the list of unscored items.
Identify the single best-matching item.
Score the item on a scale of 0-3 based on the frequency or severity described by the user:
- 0: Not at all
- 1: Several days
- 2: More than half the days
- 3: Nearly every day

If the user's message does not clearly relate to ANY of the items in the list, you MUST return 'none' for the item_id. Do not try to force a match.

{format_instructions}
"""

scoring_prompt = PromptTemplate(
    template=SCORING_PROMPT_TEMPLATE,
    input_variables=["user_input", "history", "unscored_items"],
    partial_variables={"format_instructions": parser.get_format_instructions()},
)

# The full chain that pipes the prompt to the LLM and then to the parser
scoring_chain = scoring_prompt | scoring_llm | parser


def get_unscored_items(scores: dict[str, AssessmentScore]) -> str:
    """Helper function to format the list of unscored items for the prompt."""
    unscored = []
    for item_id, score_obj in scores.items():
        # An item is considered "unscored" if its score is 0.
        if score_obj.score == 0:
            unscored.append(f"- {item_id}: {score_obj.question}")
    return "\n".join(unscored) if unscored else "None"


async def analyze_and_score_message(session_state: SessionState, user_input: str) -> SessionState:
    """
    Analyzes the user's message, scores it, and updates the session state.
    """
    # Create a string representation of the history
    history_str = "\n".join([f"{msg['human'] if 'human' in msg else 'AI'}: {msg.get('human') or msg.get('ai')}" for msg in session_state.history[-4:]]) # Last 4 turns for context

    # Get combined list of all unscored items
    unscored_phq9 = get_unscored_items(session_state.scores.phq9)
    unscored_gad7 = get_unscored_items(session_state.scores.gad7)
    unscored_bdi = get_unscored_items(session_state.scores.bdi)
    unscored_hamd = get_unscored_items(session_state.scores.hamd)

    all_unscored_items = f"PHQ-9 Items:\n{unscored_phq9}\n\nGAD-7 Items:\n{unscored_gad7}\n\nBDI Items:\n{unscored_bdi}\n\nHAM-D Items:\n{unscored_hamd}"

    try:
        # Invoke the scoring chain
        result = await scoring_chain.ainvoke({
            "user_input": user_input,
            "history": history_str,
            "unscored_items": all_unscored_items
        })

        item_id = result.get('item_id')

        # If the LLM found a match, update the score in the session state
        if item_id and item_id != 'none':
            score_value = result.get('score')
            print(f"--- SCORING ENGINE ---")
            print(f"Match Found: {item_id}, Score: {score_value}")
            print(f"Reasoning: {result.get('reasoning')}")
            print(f"----------------------")

            # Determine which assessment the item belongs to and update it
            if item_id.startswith("phq9"):
                session_state.scores.phq9[item_id].score = score_value
            elif item_id.startswith("gad7"):
                session_state.scores.gad7[item_id].score = score_value
            elif item_id.startswith("bdi"):
                session_state.scores.bdi[item_id].score = score_value
            elif item_id.startswith("hamd"):
                session_state.scores.hamd[item_id].score = score_value

    except json.JSONDecodeError:
        print("Scoring Error: LLM did not return valid JSON.")
    except Exception as e:
        print(f"An unexpected error occurred in the scoring engine: {e}")

    return session_state