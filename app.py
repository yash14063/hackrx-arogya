import os
import time
from typing import List, Optional
from fastapi import FastAPI, Header, HTTPException, Request
from pydantic import BaseModel
from fastapi.responses import JSONResponse
import openai

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
HACKRX_BEARER_TOKEN = os.getenv("HACKRX_BEARER_TOKEN", "changeme")
if OPENAI_API_KEY:
    openai.api_key = OPENAI_API_KEY

app = FastAPI(title="HackRx Arogya Sanjeevani Webhook")

POLICY_TEXT = """
Arogya Sanjeevani Policy - Key Points:
- Grace Period: 30 days after due date for premium payment.
- Initial waiting period: 30 days for illness, day 1 for accidents.
- Pre-existing diseases covered after 36 months.
- Room rent: 2% of Sum Insured, max Rs.5,000/day.
- ICU: 5% of Sum Insured, max Rs.10,000/day.
- Cataract: 25% Sum Insured or Rs.40,000, whichever lower.
- AYUSH inpatient: up to Sum Insured.
- Co-payment: 5% (<=75yrs), 15% (>75yrs).
- Pre-hospitalization: 30 days; Post-hospitalization: 60 days.
"""

class RunRequest(BaseModel):
    documents: Optional[str]
    questions: List[str]

@app.post("/hackrx/run")
async def hackrx_run(req: Request, authorization: Optional[str] = Header(None)):
    start = time.time()
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Missing or invalid Authorization header")
    token = authorization.split(" ",1)[1]
    if token != HACKRX_BEARER_TOKEN:
        raise HTTPException(status_code=403, detail="Invalid bearer token")

    body = await req.json()
    questions = body.get("questions", [])
    if not questions:
        raise HTTPException(status_code=400, detail="No questions provided")

    answers = []
    for q in questions:
        if OPENAI_API_KEY:
            prompt = f"Answer the question using only the policy text:\n{POLICY_TEXT}\n\nQuestion: {q}"
            resp = openai.ChatCompletion.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": "You are a concise assistant for insurance policies."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=200,
                temperature=0.0
            )
            ans = resp.choices[0].message["content"].strip()
        else:
            ans = "OpenAI API key not set. Cannot answer."
        answers.append(ans)

    processing_ms = int((time.time() - start) * 1000)
    return JSONResponse(content={
        "answers": answers,
        "success": True,
        "processing_ms": processing_ms
    })

@app.get("/")
def root():
    return {"status": "ok", "message": "HackRx webhook running"}
