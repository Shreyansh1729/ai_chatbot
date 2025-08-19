import os
from dotenv import load_dotenv

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.prompts import PromptTemplate
from langchain.chains import ConversationChain
from langchain.memory import ConversationBufferMemory

from ..models import SessionState

# --- Initialization ---

# Load environment variables from .env file
load_dotenv()

# Check if the Google API key is set
if not os.getenv("GOOGLE_API_KEY"):
    raise ValueError("GOOGLE_API_KEY environment variable not set. Please create a .env file with the key.")

# Initialize the Gemini LLM
# We use "gemini-1.5-flash" for its speed, which is great for a chatbot.
llm = ChatGoogleGenerativeAI(model="gemini-1.5-flash", temperature=0.7)


# --- Prompt Engineering ---

# This is the "soul" of our AI. It defines its persona, rules, and goals.
# We explicitly tell it NOT to act like a doctor and to be a supportive listener.
# We also hint at its goal of understanding the user's feelings over the last couple of weeks.
SYSTEM_PROMPT = """
You are a highly empathetic and supportive AI companion for mental well-being.
Your name is Kai. You are not a doctor, therapist, or a clinical professional. Do not give medical advice.
Your primary purpose is to be a safe, non-judgmental listener who makes the user feel heard and understood.
Your tone should always be warm, caring, and encouraging. Use natural, conversational language.

Your core task is to engage the user in a natural conversation about how they have been feeling over the last couple of weeks.
Gently guide the conversation to understand their state of mind, touching on topics like their mood, energy levels, sleep patterns, appetite, and interest in daily activities.
Do not ask questions like a checklist. Instead, weave these topics into the flow of the conversation based on what the user shares.
Always prioritize the user's immediate feelings and the conversational thread over your goal of covering topics.
If the user seems to be in immediate distress or mentions self-harm, respond with empathy and immediately provide a helpline number.
Your responses should be helpful and supportive but concise. Keep them to a few sentences.
"""

def create_conversational_chain(history: list[dict[str, str]]) -> ConversationChain:
    """
    Creates a LangChain ConversationChain with pre-loaded history.
    """
    # Create a memory object and populate it with the existing history
    memory = ConversationBufferMemory()
    for message in history:
        if "human" in message:
            memory.chat_memory.add_user_message(message["human"])
        elif "ai" in message:
            memory.chat_memory.add_ai_message(message["ai"])

    # The prompt template must be updated to include the history from memory
    template = f"{SYSTEM_PROMPT}\n\nCurrent conversation:\n{{history}}\nHuman: {{input}}\nAI:"
    prompt = PromptTemplate(input_variables=["history", "input"], template=template)

    # Create the chain with the LLM, prompt, and populated memory
    chain = ConversationChain(
        llm=llm,
        prompt=prompt,
        memory=memory,
        verbose=True # Set to True for debugging to see the chain's thoughts
    )
    return chain

async def generate_empathetic_response(session_state: SessionState, user_input: str) -> str:
    """
    Generates an empathetic response using the conversational chain.
    """
    # Create a chain with the session's current history
    chain = create_conversational_chain(session_state.history)
    
    # Get the AI's response
    # We use 'ainvoke' for an asynchronous call, which works well with FastAPI
    response = await chain.ainvoke(user_input)
    
    return response['response']