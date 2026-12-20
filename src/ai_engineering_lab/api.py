import os
from contextlib import asynccontextmanager

import openai
import psycopg
from dotenv import load_dotenv
from fastapi import FastAPI, Request, Response
from google import genai

from ai_engineering_lab.ask import ask
from ai_engineering_lab.ask_models import AskRequest, AskResult

LLM_UNAVAILABLE = "llm_unavailable"


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Runs once, when the server starts
    load_dotenv()
    app.state.genai_client = genai.Client()
    app.state.openai_client = openai.OpenAI(
        api_key=os.environ["OPENROUTER_API_KEY"],
        base_url=os.environ["OPENROUTER_BASE_URL"],
        max_retries=3,
        timeout=30,
    )
    app.state.model = os.environ["OPENROUTER_MODEL"]
    app.state.db_url = os.environ["DATABASE_URL"]
    yield  # the server answers requests here, until Ctrl+C


app = FastAPI(lifespan=lifespan)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/ask")
def ask_question(request: Request, body: AskRequest, response: Response) -> AskResult:
    model = request.app.state.model
    embedding_client = request.app.state.genai_client
    llm_client = request.app.state.openai_client
    with psycopg.connect(request.app.state.db_url) as conn:
        ask_result = ask(
            question=body.question,
            ticker=body.ticker,
            fiscal_year=body.fiscal_year,
            fiscal_quarter=body.fiscal_quarter,
            model=model,
            embedding_client=embedding_client,
            db_connection=conn,
            openai_client=llm_client,
        )
    if ask_result.reason == LLM_UNAVAILABLE:
        response.status_code = 503
    return ask_result
