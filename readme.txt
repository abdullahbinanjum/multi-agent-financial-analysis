Project Name
Multi-Agent Financial & Web Analysis Tool

Short Description
This is a Streamlit web application that demonstrates a multi-agent system for financial and web analysis. It uses the agno framework to orchestrate a team of specialized agents, powered by the Groq API, to deliver comprehensive, structured responses to user queries.

Features
Multi-Agent Coordination: A central "Team Lead" agent orchestrates specialized agents for news, financial data, and sentiment analysis.

Real-time Data: Utilizes tools like DuckDuckGoTools and YFinanceTools to fetch the latest information on stocks and general topics.

Flexible UI: The Streamlit interface allows users to choose between a full multi-agent analysis or a single-agent task.

Clear Output: Responses are formatted using Markdown for easy readability, with distinct sections for different types of analysis.

How to Run
Clone the repository:

Bash

git clone https://github.com/your-username/multi-agent-financial-analysis.git
cd multi-agent-financial-analysis
Set up a virtual environment:

Bash

python -m venv venv
.\venv\Scripts\activate
Install dependencies:

Bash

pip install -r requirements.txt
Set your API key:
Create a .env file in the project root and add your Groq API key:

GROQ_API_KEY="YOUR_GROQ_API_KEY_HERE"
Run the Streamlit application:

Bash

streamlit run app.py
Note: If you encounter an ImportError, ensure you have the latest versions of the required libraries installed via pip install --upgrade -r requirements.txt. The googlesearch-python package is an optional dependency; if not installed, the application will automatically fall back to DuckDuckGo for web searches.







