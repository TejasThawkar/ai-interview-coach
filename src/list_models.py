
import os
from dotenv import load_dotenv
from google import genai

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise RuntimeError("GEMINI_API_KEY is missing from .env")

client = genai.Client(api_key=api_key)

print("\nAvailable Gemini models:\n")

try:
    for model in client.models.list():
        supported_methods = getattr(model, "supported_actions", None)

        if supported_methods and "generateContent" not in supported_methods:
            continue

        print(f"Name: {model.name}")
        print(f"Display name: {model.display_name}")
        print(f"Supported actions: {supported_methods}")
        print("-" * 50)

except Exception as error:
    print(f"Model discovery failed: {type(error).__name__}: {error}")

finally:
    client.close()
