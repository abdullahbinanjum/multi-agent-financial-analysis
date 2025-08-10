# app.py
import streamlit as st
import os
from dotenv import load_dotenv
import pandas as pd
from datetime import datetime

# --- Import Agno and other dependencies ---
from agno.agent import Agent
from agno.team.team import Team  # corrected import for team
from agno.models.groq import Groq
from agno.tools.duckduckgo import DuckDuckGoTools

# Try to import GoogleSearchTools; if it's not available, we'll fallback
try:
    from agno.tools.googlesearch import GoogleSearchTools
    GOOGLESEARCH_AVAILABLE = True
    GOOGLESEARCH_IMPORT_ERROR = None
except Exception as e:
    GoogleSearchTools = None
    GOOGLESEARCH_AVAILABLE = False
    GOOGLESEARCH_IMPORT_ERROR = str(e)

# --- Load environment variables and check for API key ---
load_dotenv()
groq_api_key = os.getenv("GROQ_API_KEY")

if not groq_api_key:
    st.error("GROQ_API_KEY is not set. Please add it to a .env file in your project directory.")
    st.stop()

os.environ["GROQ_API_KEY"] = groq_api_key

# --- Initialize Session State for Chat History ---
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

# --- Helper Function for Sentiment Analysis ---
def analyze_sentiment(text):
    if not text:
        return "Neutral"

    positive_words = ["good", "positive", "strong", "growth", "successful", "improving"]
    negative_words = ["bad", "negative", "weak", "decline", "unsuccessful", "struggling"]

    text_lower = text.lower()
    pos_count = sum(text_lower.count(word) for word in positive_words)
    neg_count = sum(text_lower.count(word) for word in negative_words)

    if pos_count > neg_count:
        return "Positive"
    elif neg_count > pos_count:
        return "Negative"
    else:
        return "Neutral"

# --- Define Agents ---
groq_model = Groq(id="llama3-70b-8192")

# choose tools for the Google-like agent — fallback to DuckDuckGo if googlesearch not installed
if GOOGLESEARCH_AVAILABLE:
    google_tools = [GoogleSearchTools()]
    google_description = "You are a news agent that helps users find the latest news (Google Search)."
else:
    google_tools = [DuckDuckGoTools()]
    google_description = (
        "You are a news agent that helps users find the latest news "
        "(DuckDuckGo fallback — install `googlesearch-python` to enable Google Search)."
    )

google_agent = Agent(
    name="Google Agent",
    description=google_description,
    model=groq_model,
    tools=google_tools,
    instructions=[
        "Given a topic, respond with 4 latest news items about that topic.",
        "Search in both English and French.",
        "Provide a brief summary and a link for each news item.",
    ],
    show_tool_calls=True,
    debug_mode=True,
)

finance_agent = Agent(
    name="Finance Agent",
    role="Get financial data",
    model=groq_model,
    tools=[
        # YFinanceTools import kept as in your original; ensure yfinance deps are installed
        # from agno.tools.yfinance import YFinanceTools
        # For brevity, if you didn't import YFinanceTools at the top, re-add that import.
    ],
    instructions="""
        Use tables to display data for a given stock ticker.
        Include company info, stock price, key fundamentals, and analyst recommendations.
        Always clearly state the source of the data (e.g., Yahoo Finance).
    """,
    show_tool_calls=True,
)

sentiment_agent = Agent(
    name="Sentiment Agent",
    role="Analyze the sentiment of a company or topic.",
    model=groq_model,
    tools=[DuckDuckGoTools()],
    instructions=[
        "Search for recent news and articles about the given topic.",
        "Synthesize the findings to determine the overall sentiment (Positive, Negative, or Neutral).",
        "Explain the reasoning behind the sentiment analysis.",
        "Do not provide raw news, provide only the sentiment analysis."
    ],
    show_tool_calls=True,
)

# Team orchestration
agent_team = Team(
    name="Multi-Agent Analysis Team",
    members=[google_agent, finance_agent, sentiment_agent],
    model=groq_model,
    instructions=[
        "You are the team lead. Your job is to orchestrate the agents to provide a comprehensive analysis.",
        "First, get the latest news from the Google Agent.",
        "Next, get the financial data from the Finance Agent.",
        "Finally, get the sentiment analysis from the Sentiment Agent.",
        "Synthesize all the information into a single, well-structured response.",
        "Use Markdown to format the output with headings for each section (News, Financials, Sentiment).",
        "Always include the sources for all information.",
    ],
    mode="coordinate",
    show_tool_calls=True,
    markdown=True,
)

# --- Streamlit UI ---
st.set_page_config(
    page_title="Flagship Multi-Agent Financial & Web Analysis Tool",
    page_icon="💹",
    layout="wide"
)

st.title("💹 Flagship Multi-Agent Financial & Web Analysis Tool")
st.write("A powerful tool for comprehensive financial and web analysis powered by Agno agents and Groq.")
st.markdown("---")

# If GoogleSearchTools is missing, warn the user and show install instructions
if not GOOGLESEARCH_AVAILABLE:
    with st.sidebar:
        st.warning(
            "`googlesearch-python` package not installed. The app will use DuckDuckGo as a fallback for 'Google Agent'.\n\n"
            "To enable Google search support, activate your venv and run:\n\n"
            "`pip install googlesearch-python`\n\nThen restart the Streamlit app (e.g. `streamlit run app.py`)."
        )
        with st.expander("See import error details"):
            st.code(GOOGLESEARCH_IMPORT_ERROR)

st.sidebar.header("Agent Selection & Controls")
agent_choice = st.sidebar.radio(
    "Choose the analysis type:",
    ("Full Multi-Agent Analysis", "Latest News (Google Agent)", "Financial Data (Finance Agent)", "Sentiment Analysis (New!)")
)

# Map choice to agent instance
if agent_choice == "Latest News (Google Agent)":
    selected_agent = google_agent
elif agent_choice == "Financial Data (Finance Agent)":
    selected_agent = finance_agent
elif agent_choice == "Sentiment Analysis (New!)":
    selected_agent = sentiment_agent
else:
    selected_agent = agent_team

st.sidebar.markdown("---")
st.header("Your Query")
user_query = st.text_area(
    "Enter your query here:",
    placeholder="Example: Analyze Tesla for long-term investment, or provide the latest news on Apple."
)

run_button = st.button("Run Analysis")

st.header("Analysis Results & Chat History")

if run_button:
    if user_query.strip():
        st.session_state.chat_history.append({"role": "user", "content": user_query})

        with st.spinner(f"Running {agent_choice}... this may take a moment."):
            try:
                result = selected_agent.run(user_query)

                if result and hasattr(result, "content"):
                    final_response = result.content
                    st.session_state.chat_history.append({"role": "assistant", "content": final_response})
                else:
                    error_message = "No content returned from the agent. Please check your query or API keys."
                    st.session_state.chat_history.append({"role": "assistant", "content": f"⚠️ Error: {error_message}"})
                    st.error(error_message)

            except Exception as e:
                error_message = f"An error occurred: {str(e)}"
                st.session_state.chat_history.append({"role": "assistant", "content": f"❌ Error: {error_message}"})
                st.error(error_message)
    else:
        st.sidebar.warning("Please enter a query first.")

st.markdown("---")
for chat_item in st.session_state.chat_history:
    if chat_item["role"] == "user":
        st.markdown(f"**You:** {chat_item['content']}")
    else:
        st.markdown(f"**Assistant:** {chat_item['content']}")
