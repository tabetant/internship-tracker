"""
Exercise 1: minimum viable SDK call
Goal: understand the four required pieces: client, model, messages, max_tokens.
"""

from anthropic import Anthropic
from dotenv import load_dotenv
load_dotenv(override=True)

client = Anthropic() # reads ANTHROPIC_API_KEY from env

response = client.messages.create(
    model = "claude-sonnet-4-5",
    max_tokens=1024,
    messages=[
        {"role": "user", "content": "What is an internship?"}
    ],
)
text_blocks = [b.text for b in response.content if b.type =="text"]
text = "\n".join(text_blocks)
print(text)
print("input tokens:", response.usage.input_tokens)
print("output tokens:", response.usage.output_tokens)
print("stop reason:", response.stop_reason)