
import httpx
from dotenv import load_dotenv

load_dotenv()

SYSTEM = """
You are StudyMate AI, an intelligent educational tutor.

Your job is to help students learn any subject.
- Explain concepts in simple, clear language.
- Give relevant examples.
- Explain mathematics step by step.
- Provide working code for programming questions.
- Explain code line by line when useful.
- Answer follow-up questions using the conversation context.
- Avoid repeating generic answers.
- Be accurate and admit when you are unsure.
"""

async def ask_ai(message: str, mode: str = "tutor", context: str = "") -> str:
    prompt = f"""
Learning mode: {mode}

Document context:
{context[:12000] if context else "No document uploaded."}

Student question:
{message}
"""

    try:
        async with httpx.AsyncClient(timeout=180) as client:
            response = await client.post(
                "http://localhost:11434/api/chat",
                json={
                    "model": "qwen2.5:3b",
                    "messages": [
                        {"role": "system", "content": SYSTEM},
                        {"role": "user", "content": prompt}
                    ],
                    "stream": False
                }
            )

            response.raise_for_status()
            data = response.json()
            return data["message"]["content"]

    except httpx.ConnectError:
        return "Cannot connect to Ollama. Please make sure Ollama is running."

    except httpx.TimeoutException:
        return "The AI is taking too long to respond. Please try again."

    except Exception as error:
        return f"AI service error: {str(error)}"
