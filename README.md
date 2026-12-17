Smart Customer Support AI

An AI-powered customer support assistant built for the hackathon using Groq and Hindsight persistent memory.

Project Overview

Smart Customer Support AI helps customers get personalized support by remembering previous interactions, order issues, communication preferences, and support history.

Key Features

- AI Customer Assistant: Answers customer queries using Groq.
- Persistent Memory: Uses Hindsight to retain and recall customer information.
- Customer-Specific Memory: Retrieves memories associated with the current customer ID.
- Order Issue Tracking: Remembers reported order problems.
- Support Ticket Management: Stores support tickets using SQLite.
- Memory Center: Supports viewing customer memory information.
- Customer Privacy: Filters recalled memories by customer ID.

Technology Stack

- Python
- Streamlit
- Groq API
- Hindsight Memory
- SQLite

Project Structure

Smart-Customer-Support-AI/
├── app.py
├── config.py
├── main.py
├── test_memory.py
├── assets/
│   └── app_icon.png
└── .gitignore

Setup Instructions

1. Clone this repository:

git clone https://github.com/mohammedburhanuddin2916-del/Smart-Customer-Support-AI.git

2. Open the project folder:

cd Smart-Customer-Support-AI

3. Create and activate a virtual environment:

python -m venv venv

Windows PowerShell:

.\venv\Scripts\Activate.ps1

4. Install dependencies:

pip install streamlit groq python-dotenv hindsight-client

5. Create a ".env" file and configure your own Groq and Hindsight API credentials. Never publish real API keys.

6. Run the application:

streamlit run app.py

Hindsight Memory Demonstration

The application uses Hindsight to:

- Store customer interactions.
- Recall previous order complaints.
- Remember customer communication preferences.
- Provide more personalized responses in future conversations.

Limitations

Live courier tracking and actual email sending are not integrated. The application does not claim that emails or notifications have been sent.

Hackathon Project

Project: Smart Customer Support AI
Focus: AI agents that learn using persistent memory
Repository: https://github.com/mohammedburhanuddin2916-del/Smart-Customer-Support-AI