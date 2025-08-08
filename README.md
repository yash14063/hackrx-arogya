# HackRx Arogya Sanjeevani Webhook

FastAPI app for HackRx answering questions from the embedded Arogya Sanjeevani policy.

## Environment Variables
- OPENAI_API_KEY: Your OpenAI API key
- HACKRX_BEARER_TOKEN: Token for HackRx authentication

## Run locally
pip install -r requirements.txt
uvicorn app:app --host 0.0.0.0 --port 8000
