from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

client = OpenAI()

model = "gpt-6.1-terra"

print(f"Using model: {model}")

response = client.responses.create(
    model=model,
    input="Explain what an AI agent is in one sentence."
)

print(response.output_text)