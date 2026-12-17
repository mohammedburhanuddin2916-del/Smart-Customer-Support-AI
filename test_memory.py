import asyncio
from hindsight_client import Hindsight

from config import (
    HINDSIGHT_API_KEY,
    HINDSIGHT_API_URL,
    HINDSIGHT_BANK_ID,
)


async def test_memory():
    client = Hindsight(
        base_url=HINDSIGHT_API_URL,
        api_key=HINDSIGHT_API_KEY,
    )

    try:
        await client.aretain(
            bank_id=HINDSIGHT_BANK_ID,
            content=(
                "CUSTOMER_ID: CUST-001\n"
                "Customer interaction: Order 7890 is delayed. "
                "Preferred update method is email."
            ),
        )

        print("Memory stored successfully!")

        result = await client.arecall(
            bank_id=HINDSIGHT_BANK_ID,
            query="Find CUST-001 order 7890 and email preference.",
        )

        print("\nRetrieved memories:")
        for memory in result.results:
            print(memory.text)

    except Exception as e:
        print("Hindsight error:", e)

    finally:
        await client.aclose()


asyncio.run(test_memory())