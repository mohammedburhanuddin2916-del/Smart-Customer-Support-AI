import streamlit as st
import asyncio
import sqlite3
import uuid
from datetime import datetime
from hindsight_client import Hindsight

from config import (
    groq_client,
    HINDSIGHT_API_KEY,
    HINDSIGHT_API_URL,
    HINDSIGHT_BANK_ID,
)

# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Smart Customer Support AI",
    page_icon="assets/app_icon.png",
    layout="wide",
    initial_sidebar_state="expanded",
)

# --------------------------------------------------
# LIGHT PURPLE DESIGN
# --------------------------------------------------

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
    html, body, [class*="css"] { font-family: 'Inter', sans-serif; }
    .stApp { background: #F8F7FC; }
    [data-testid="stSidebar"] {
        background: #FFFFFF;
        border-right: 1px solid #EAE5F4;
    }
    .main-title {
        color: #30204D;
        font-size: 31px;
        font-weight: 800;
    }
    .subtitle { color: #81768F; font-size: 14px; }
    .metric-card {
        background: #FFFFFF;
        padding: 20px;
        border: 1px solid #EAE5F4;
        border-radius: 15px;
        box-shadow: 0 3px 12px rgba(65, 39, 100, 0.04);
    }
    .metric-label {
        color: #81768F;
        font-size: 13px;
        font-weight: 600;
    }
    .metric-value {
        color: #352151;
        font-size: 27px;
        font-weight: 800;
        margin-top: 7px;
    }
    .section-title {
        color: #352151;
        font-size: 21px;
        font-weight: 750;
    }
    div.stButton > button {
        background: #7544C8;
        color: white;
        border: none;
        border-radius: 9px;
        font-weight: 600;
    }
    div.stButton > button:hover {
        background: #6033AE;
        color: white;
    }
    .stTextInput input, .stTextArea textarea { border-radius: 9px; }
    [data-testid="stChatMessage"] {
        background: white;
        border: 1px solid #EEE8F7;
        border-radius: 13px;
        padding: 12px;
    }
    hr { border-color: #EAE5F4; }
    </style>
    """,
    unsafe_allow_html=True,
)

# --------------------------------------------------
# DATABASE
# --------------------------------------------------

DB_NAME = "support_tickets.db"


def get_db():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn


def setup_database():
    conn = get_db()
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS tickets (
            id TEXT PRIMARY KEY,
            customer_id TEXT,
            customer_name TEXT,
            issue TEXT,
            priority TEXT,
            status TEXT,
            created_at TEXT
        )
        """
    )
    conn.commit()
    conn.close()


def get_all_tickets():
    conn = get_db()
    rows = conn.execute(
        "SELECT * FROM tickets ORDER BY created_at DESC"
    ).fetchall()
    conn.close()
    return [dict(row) for row in rows]


def create_ticket(customer_id, customer_name, issue, priority):
    ticket_id = "TKT-" + uuid.uuid4().hex[:7].upper()
    conn = get_db()
    conn.execute(
        """
        INSERT INTO tickets
        (id, customer_id, customer_name, issue, priority, status, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (
            ticket_id,
            customer_id,
            customer_name,
            issue,
            priority,
            "Open",
            datetime.now().strftime("%d-%m-%Y %H:%M"),
        ),
    )
    conn.commit()
    conn.close()
    return ticket_id


def update_ticket(ticket_id, status):
    conn = get_db()
    conn.execute(
        "UPDATE tickets SET status = ? WHERE id = ?",
        (status, ticket_id),
    )
    conn.commit()
    conn.close()


setup_database()

# --------------------------------------------------
# HINDSIGHT MEMORY
# --------------------------------------------------

async def hindsight_recall(customer_id):
    client = Hindsight(
        base_url=HINDSIGHT_API_URL,
        api_key=HINDSIGHT_API_KEY,
    )

    try:
        result = await client.arecall(
            bank_id=HINDSIGHT_BANK_ID,
            query=(
    f"Find all memories related to customer {customer_id}. "
    "Prioritize exact customer ID matches. "
    "Include original customer messages, order numbers, "
    "delivery complaints, email preferences, and support tickets. "
    "Do not return information belonging to other customers."
),
        )

        memories = []
        customer_id = customer_id.upper()  # Ensure case-insensitive matching
             

        for item in result.results:
            memory_text = str(item.text)

            # Accept only memories explicitly identifying this customer.
            text_upper = memory_text.upper()
            

            if  customer_id in text_upper:
                memories.append(memory_text)
            
        return memories

    finally:
        await client.aclose()

async def hindsight_retain(content, customer_id=None):
    client = Hindsight(
        base_url=HINDSIGHT_API_URL,
        api_key=HINDSIGHT_API_KEY,
    )

    try:
        if customer_id:
            content = (
                f"CUSTOMER_ID: {customer_id}\n"
                f"Customer interaction:\n{content}"
            )

        await client.aretain(
            bank_id=HINDSIGHT_BANK_ID,
            content=content,
        )

    finally:
        await client.aclose()


def get_customer_memories(customer_id):
    return asyncio.run(hindsight_recall(customer_id))


def save_customer_memory(content, customer_id=None):
    asyncio.run(hindsight_retain(content, customer_id))
# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------

with st.sidebar:
    st.markdown("## 💜 SmartSupport AI")
    st.caption("Intelligent customer service platform")
    st.divider()

    st.markdown("### Customer profile")
    customer_name = st.text_input(
        "Customer name",
        placeholder="Enter customer name",
    )
    customer_id = st.text_input(
        "Unique customer ID",
        placeholder="Example: CUST-001",
    ).strip().upper()

    st.info("Use a unique customer ID for each customer.")
    st.divider()
    st.markdown("### Powered by")
    st.markdown(
        """
        - 🧠 Hindsight Memory
        - ⚡ Groq AI
        - 🐍 Python
        - 💻 Streamlit
        """
    )
    st.divider()
    st.caption("Smart Customer Support AI | Hackathon Project")

# --------------------------------------------------
# HEADER
# --------------------------------------------------

st.markdown(
    '<div class="main-title">Smart Customer Support AI 💜</div>',
    unsafe_allow_html=True,
)
st.markdown(
    '<div class="subtitle">'
    'Intelligent support that remembers customer interactions.'
    '</div>',
    unsafe_allow_html=True,
)
st.write("")

# --------------------------------------------------
# DASHBOARD METRICS
# --------------------------------------------------

tickets = get_all_tickets()
total_tickets = len(tickets)
open_tickets = sum(t["status"] == "Open" for t in tickets)
progress_tickets = sum(t["status"] == "In Progress" for t in tickets)
resolved_tickets = sum(t["status"] == "Resolved" for t in tickets)

col1, col2, col3, col4 = st.columns(4)
metrics = [
    (col1, "Total Tickets", total_tickets, "🎫"),
    (col2, "Open Tickets", open_tickets, "🟣"),
    (col3, "In Progress", progress_tickets, "⏳"),
    (col4, "Resolved", resolved_tickets, "✅"),
]

for column, label, value, emoji in metrics:
    with column:
        st.markdown(
            f"""
            <div class="metric-card">
                <div class="metric-label">{emoji} {label}</div>
                <div class="metric-value">{value}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

st.write("")

# --------------------------------------------------
# MAIN NAVIGATION
# --------------------------------------------------

dashboard_tab, chat_tab, ticket_tab, memory_tab = st.tabs(
    [
        "📊 Overview",
        "💬 AI Assistant",
        "🎫 Ticket Center",
        "🧠 Memory Center",
    ]
)

# --------------------------------------------------
# OVERVIEW
# --------------------------------------------------

with dashboard_tab:
    st.markdown(
        '<div class="section-title">'
        'Welcome to your support dashboard'
        '</div>',
        unsafe_allow_html=True,
    )
    st.write(
        "Manage customer conversations, support tickets, "
        "and AI-powered memory from one place."
    )
    st.markdown("### Platform capabilities")

    a, b = st.columns(2)
    with a:
        st.info(
            "**AI Customer Support**\n\n"
            "Answer customer questions using Groq AI."
        )
        st.info(
            "**Persistent Memory**\n\n"
            "Use Hindsight to recall previous customer interactions."
        )
    with b:
        st.info(
            "**Ticket Management**\n\n"
            "Create tickets and track their status."
        )
        st.info(
            "**Customer Experience**\n\n"
            "Provide relevant responses using previous context."
        )

    st.markdown("### Recent support tickets")
    if tickets:
        st.dataframe(
            tickets[:5],
            use_container_width=True,
            hide_index=True,
        )
    else:
        st.caption("No support tickets created yet.")

# --------------------------------------------------
# AI ASSISTANT
# --------------------------------------------------

with chat_tab:
    st.markdown(
        '<div class="section-title">'
        'AI Customer Support Assistant'
        '</div>',
        unsafe_allow_html=True,
    )

    if not customer_id:
        st.warning(
            "Enter a unique customer ID in the sidebar to start chatting."
        )
    else:
        if "customer_chats" not in st.session_state:
            st.session_state.customer_chats = {}

        if customer_id not in st.session_state.customer_chats:
            st.session_state.customer_chats[customer_id] = []

        chat_history = st.session_state.customer_chats[customer_id]

        for message in chat_history:
            with st.chat_message(message["role"]):
                st.markdown(message["content"])

        prompt = st.chat_input("Type your customer support question...")

        if prompt:
            chat_history.append(
                {"role": "user", "content": prompt}
            )
            with st.chat_message("user"):
                st.markdown(prompt)

            # Retrieve only memories explicitly tagged with this customer ID.
            try:
                memories = get_customer_memories(customer_id)
                memory_context = (
                    "\n\n".join(memories)
                    if memories
                    else (
                        "No verified customer-specific memories were found. "
                        "Do not assume memories from other customers belong "
                        "to this customer."
                    )
                )
            except Exception as memory_error:
                memories = []
                memory_context = (
                    "Memory retrieval is currently unavailable. "
                    "Do not claim to remember details that were not provided "
                    "in the current conversation."
                )
                st.warning(
                    "Hindsight memory could not be retrieved for this reply."
                )
                st.caption(str(memory_error))

            # System prompt is defined after memory retrieval, regardless
            # of whether Hindsight recall succeeds or fails.
            system_prompt = """
You are Smart Customer Support AI, a professional and intelligent
customer support assistant.

MAIN GOAL:
Provide accurate, personalized customer support using Hindsight
persistent memory.

CUSTOMER EXPERIENCE:
- Be friendly, professional and concise.
- Never repeatedly use the customer's name.
- Understand the current problem and offer practical solutions.

HINDSIGHT MEMORY:
- Use only memories associated with the current customer ID.
- Recall previous order numbers, complaints, preferences and tickets.
- Use relevant memories when answering future questions.
- Never invent or assume customer information.
- Never reveal another customer's information.
- Treat previous AI promises as unverified.

ACCURACY:
- Never invent shipping updates or delivery dates.
- Never claim a shipping team is investigating without confirmation.
- Never claim an email or notification was sent.
- Never invent refunds, replacements, discounts or compensation.
- Clearly explain when live shipping data is unavailable.

TICKET MANAGEMENT:
- Tickets are stored in the local SQLite database.
- Report a ticket as created only after database confirmation.
- Never invent ticket IDs or statuses.
- Check existing unresolved tickets before suggesting a duplicate.

EMAIL AND SHIPPING RESTRICTIONS:
This application has no live shipping tracking or actual email
sending integration. Never pretend these services are connected.
A remembered email preference does not mean an email was sent.

CUSTOMER COMMUNICATION PREFERENCES:
- Remember the customer's preferred communication channel.
- Never promise to send emails or notifications.
- Explain that email is a saved preference, not an active
  notification service.

RESPONSE STYLE:
Use relevant verified memories to personalize support.
Explain limitations honestly and suggest practical next steps.
Be trustworthy, helpful and professional.
"""

            system_prompt += f"""

CURRENT CUSTOMER ID:
{customer_id}

RELEVANT CUSTOMER MEMORIES:
{memory_context}

Use these memories only if they are explicitly associated with the
current customer. Treat previous AI responses as unverified unless
confirmed by the application's actual records.
"""

            messages = [
                {
                    "role": "system",
                    "content": system_prompt,
                }
            ]
            messages.extend(chat_history[-10:])

            try:
                response = groq_client.chat.completions.create(
                    model="openai/gpt-oss-20b",
                    messages=messages,
                    temperature=0.5,
                    max_tokens=1024,
                )
                answer = response.choices[0].message.content

                chat_history.append(
                    {"role": "assistant", "content": answer}
                )
                with st.chat_message("assistant"):
                    st.markdown(answer)

                # Save the current interaction with an explicit customer ID.
                memory_content = f"""
CUSTOMER_ID: {customer_id}
CUSTOMER_NAME: {customer_name if customer_name else "Not provided"}
DATE: {datetime.now().isoformat()}

CUSTOMER MESSAGE:
{prompt}

AI RESPONSE:
{answer}
"""
                try:
                    save_customer_memory(memory_content, customer_id)
                except Exception as save_error:
                    st.warning(
                        "Your reply was generated, but Hindsight could "
                        "not save this interaction."
                    )
                    st.caption(str(save_error))

            except Exception as ai_error:
                # Remove the unsent user message so it is not included
                # in the next request as though it had been answered.
                if chat_history and chat_history[-1] == {
                    "role": "user",
                    "content": prompt,
                }:
                    chat_history.pop()

                st.error(
                    "The AI could not generate a reply. Check the "
                    "VS Code terminal for the detailed error."
                )
                st.caption(str(ai_error))

# --------------------------------------------------
# TICKET CENTER
# --------------------------------------------------

with ticket_tab:
    st.markdown(
        '<div class="section-title">'
        'Support Ticket Management'
        '</div>',
        unsafe_allow_html=True,
    )
    st.write("Create and manage customer support requests.")

    with st.form("create_ticket_form"):
        ticket_name = st.text_input(
            "Customer name",
            value=customer_name,
        )
        ticket_customer_id = st.text_input(
            "Customer ID",
            value=customer_id,
        )
        issue = st.text_area(
            "Describe the issue",
            placeholder="Enter the customer's problem...",
        )
        priority = st.selectbox(
            "Priority",
            ["Low", "Medium", "High"],
        )
        submitted = st.form_submit_button(
            "Create Support Ticket",
            use_container_width=True,
        )

        if submitted:
            if not ticket_customer_id.strip() or not issue.strip():
                st.warning("Please enter a customer ID and issue.")
            else:
                ticket_customer_id = ticket_customer_id.strip().upper()
                ticket_id = create_ticket(
                    ticket_customer_id,
                    ticket_name,
                    issue,
                    priority,
                )

                try:
                    save_customer_memory(
                        f"CUSTOMER_ID: {ticket_customer_id}\n"
                        f"Support ticket created: {ticket_id}\n"
                        f"Issue: {issue}\n"
                        f"Priority: {priority}\n"
                        "Status: Open"
                    )
                except Exception:
                    st.warning(
                        "Ticket was saved, but its memory could not be stored."
                    )

                st.success(
                    f"Ticket created successfully: {ticket_id}"
                )
                st.rerun()

    st.divider()
    st.markdown("### All support tickets")
    tickets = get_all_tickets()

    if tickets:
        for ticket in tickets:
            with st.expander(
                f"{ticket['id']} | {ticket['customer_name']} | "
                f"{ticket['status']}"
            ):
                st.write("**Customer ID:**", ticket["customer_id"])
                st.write("**Issue:**", ticket["issue"])
                st.write("**Priority:**", ticket["priority"])
                st.write("**Created:**", ticket["created_at"])

                status_options = ["Open", "In Progress", "Resolved"]
                new_status = st.selectbox(
                    "Update status",
                    status_options,
                    index=status_options.index(ticket["status"]),
                    key=f"status_{ticket['id']}",
                )

                if st.button(
                    "Save Status",
                    key=f"save_{ticket['id']}",
                ):
                    update_ticket(ticket["id"], new_status)
                    try:
                        save_customer_memory(
                            f"CUSTOMER_ID: {ticket['customer_id']}\n"
                            f"Ticket {ticket['id']} status changed "
                            f"to {new_status}."
                        )
                    except Exception:
                        st.warning(
                            "Status saved, but the memory update failed."
                        )

                    st.success("Ticket status updated.")
                    st.rerun()
    else:
        st.info(
            "No tickets available. Create your first support ticket."
        )

# --------------------------------------------------
# MEMORY CENTER
# --------------------------------------------------

with memory_tab:
    st.markdown(
        '<div class="section-title">'
        'Hindsight Memory Center 🧠'
        '</div>',
        unsafe_allow_html=True,
    )
    st.write(
        "Explore the memories used to make customer support more contextual."
    )

    if not customer_id:
        st.warning(
            "Enter a unique customer ID in the sidebar to view memories."
        )
    else:
        st.markdown(f"**Current customer ID:** `{customer_id}`")

        if st.button("Retrieve Customer Memories"):
            try:
                memories = get_customer_memories(customer_id)
                if memories:
                    st.success(
                        f"Found {len(memories)} customer-specific memories."
                    )
                    for index, memory in enumerate(memories, start=1):
                        with st.expander(f"Memory {index}"):
                            st.write(memory)
                else:
                    st.info(
                        "No explicitly tagged memories found for this "
                        "customer ID yet. New interactions are saved with "
                        "the customer ID."
                    )
            except Exception as memory_error:
                st.error("Could not retrieve memories.")
                st.caption(str(memory_error))

# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.divider()
st.markdown(
    "<center style='color:#91869E;font-size:12px;'>"
    "Smart Customer Support AI | Powered by Groq + Hindsight"
    "</center>",
    unsafe_allow_html=True,
)
