import openai
from config import OLLAMA_BASE_URL, MODEL_NAME

openai.api_base = OLLAMA_BASE_URL
openai.api_key = "ollama"

try:
    response = openai.ChatCompletion.create(
        model=MODEL_NAME,
        messages=[{"role": "user", "content": "What is 2+2? Answer with just the number."}],
        temperature=0.0
    )
    print("API response:", response.choices[0].message.content)
except Exception as e:
    print("Error:", e)