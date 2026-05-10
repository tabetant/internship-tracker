from anthropic import Anthropic
from dotenv import load_dotenv
load_dotenv(override=True)

client = Anthropic() # reads ANTHROPIC_API_KEY from env

contents = ["Company: Stripe. Role: Software Engineering Intern, Summer 2027. Location: Toronto, Canada.",
            "Company: Walmart. Role: Cashier (Part-time). Location: Mississauga, Canada.",
            "Company: Goldman Sachs. Role: Investment Banking Summer Analyst 2027. Location: New York, USA."]

for c in contents:
    response = client.messages.create(
        model = "claude-sonnet-4-5",
        max_tokens=1024,
        messages=[
            {"role": "user", "content": c}
    ],
    system="You are a strict evaluator of internship postings for a 2nd-year Computer Engineering student at the University of Toronto, targeting Summer 2027. You score postings 0-100 based on relevance. You always respond in this exact format: SCORE: <number> on the first line, REASON: <one sentence> on the second line.",
    )
    text_blocks = [b.text for b in response.content if b.type == "text"]
    text = "\n".join(text_blocks)
    print(text)
    print("input tokens:", response.usage.input_tokens)
    print("output tokens:", response.usage.output_tokens)
    print("stop reason:", response.stop_reason)