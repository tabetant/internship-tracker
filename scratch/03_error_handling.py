from dotenv import load_dotenv
import tenacity
import anthropic
import tenacity

load_dotenv(override=True)
client = anthropic.Anthropic()

def parse_response(text: str) -> tuple[int, str]:
    lines = text.splitlines()
    score_line = next((line for line in lines if line.startswith("SCORE:")), None)
    reason_line = next((line for line in lines if line.startswith("REASON:")), None)

    if score_line is None or reason_line is None:
        raise ValueError("Response format is incorrect. Expected 'SCORE: <number>' and 'REASON: <text>'.")

    try:
        score = int(score_line.split("SCORE:")[1].strip())
    except ValueError:
        raise ValueError("Score is not a valid integer.")

    reason = reason_line.split("REASON:")[1].strip()
    return score, reason
@tenacity.retry(
    wait=tenacity.wait_exponential(multiplier=1, min=4, max=10),
    stop=tenacity.stop_after_attempt(5),
    retry=tenacity.retry_if_exception_type((
        anthropic.RateLimitError,
        anthropic.APIConnectionError,
        anthropic.APITimeoutError,
        anthropic.APIStatusError,
    )),
    reraise=True,
)
def score_posting(content: str) -> tuple[int, str, dict]:

    response = client.messages.create(
        model = "claude-sonnet-4-5",
        max_tokens=1024,
        messages=[
            {"role": "user", "content": content}
        ],
        system="You are a strict evaluator of internship postings for a 2nd-year Computer Engineering student at the University of Toronto, targeting Summer 2027. You score postings 0-100 based on relevance. You always respond in this exact format: SCORE: <number> on the first line, REASON: <one sentence> on the second line.",
    )
    text_blocks = [b.text for b in response.content if b.type == "text"]
    text = "\n".join(text_blocks)
    score, reason = parse_response(text)
    return (score, reason, response.usage.model_dump())

contents = [
    "Company: Stripe. Role: Software Engineering Intern, Summer 2027. Location: Toronto, Canada.",
    "Company: Walmart. Role: Cashier (Part-time). Location: Mississauga, Canada.",
    "Company: Goldman Sachs. Role: Investment Banking Summer Analyst 2027. Location: New York, USA."
]

total_input = 0
total_output = 0
succeeded = 0
failed = 0
for c in contents:
    try:
        score, reason, usage = score_posting(c)
        in_tok = usage['input_token']
        out_tok = usage['output_token']
        succeeded += 1
        total_input += in_tok
        total_output += out_tok
        print(f"Score: {score}, Reason: {reason}")
    except ValueError as e:
        failed += 1
        print(f"Failed to score posting: {e}")
    except anthropic.AuthenticationError:
        raise
    except Exception as e:
        failed += 1
        print(f"API failure after some retries: {e}")
print(f"\nSummary: {succeeded} succeeded, {failed} failed")
print(f"Total tokens: {total_input} input, {total_output} output")
