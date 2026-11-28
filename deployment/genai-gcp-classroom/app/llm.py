import os
from dotenv import load_dotenv
from openai import AsyncOpenAI
 
load_dotenv()
 
async def generate_response(message: str) -> str:
    # Read the credential only when a chat request arrives.
    # Tests can mock this function without needing a real key.
    async with AsyncOpenAI(
        api_key=os.environ["OPENAI_API_KEY"],
        timeout=30.0,
        max_retries=1,
    ) as client:
        response = await client.chat.completions.create(
            model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
            messages=[
                {"role": "system", "content": (
                    "You are a helpful customer support assistant. "
                    "Provide clear, professional and concise answers."
                )},
                {"role": "user", "content": message},
            ],
        )
    return response.choices[0].message.content