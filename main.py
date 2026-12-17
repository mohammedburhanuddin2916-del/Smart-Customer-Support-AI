from config import groq_client, hindsight_client, HINDSIGHT_BANK_ID

print("===== SMART CUSTOMER SUPPORT AI =====")

customer_id = input("Enter customer name: ")

print("\nHello! How can I help you today?")
print("Type 'exit' to stop.\n")

while True:
    user_message = input("Customer: ")

    if user_message.lower() == "exit":
        print("Thank you for contacting support!")
        break

    try:
        # 1. Retrieve previous customer memories
        result = hindsight_client.recall(
            bank_id=HINDSIGHT_BANK_ID,
            query=f"Previous issues and preferences of customer {customer_id}"
        )

        memories = "\n".join(
            memory.text for memory in result.results
        ) or "No previous memories found."

        # 2. Generate an AI response using memories
        response = groq_client.chat.completions.create(
            model="openai/gpt-oss-120b",
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are a friendly customer support assistant. "
                        "Use the customer's previous memories when relevant. "
                        "Give clear and helpful answers."
                    )
                },
                {
                    "role": "user",
                    "content": (
                        f"Customer: {customer_id}\n"
                        f"Previous memories: {memories}\n"
                        f"Current message: {user_message}"
                    )
                }
            ]
        )

        ai_reply = response.choices[0].message.content

        print("\nSupport AI:", ai_reply)

        # 3. Save the conversation for future learning
        hindsight_client.retain(
            bank_id=HINDSIGHT_BANK_ID,
            content=(
                f"Customer: {customer_id}. "
                f"Customer message: {user_message}. "
                f"Support response: {ai_reply}"
            )
        )

    except Exception as e:
        print("Error:", e)

hindsight_client.close()