import os

from dotenv import load_dotenv
from google import genai

from shopsql.adapters.audit import JsonlAuditLog
from shopsql.adapters.database import SqliteDatabase
from shopsql.adapters.llm import GeminiClient
from shopsql.config import DATABASE_PATH, LOG_PATH
from shopsql.errors import ConfigError
from shopsql.pipeline import Pipeline
from shopsql.seed import build_database


def create_llm():
    api_key = os.getenv("GEMINI_API_KEY")
    model = os.getenv("GEMINI_MODEL")
    if not api_key or not model:
        raise ConfigError("Set GEMINI_API_KEY and GEMINI_MODEL in the .env file")
    return GeminiClient(genai.Client(api_key=api_key), model)


def create_pipeline(summarise=None):
    load_dotenv()
    if summarise is None:
        summarise = os.getenv("SUMMARISE_WITH_AI", "true").lower() != "false"
    llm = create_llm()
    if not DATABASE_PATH.exists():
        build_database(DATABASE_PATH)
    return Pipeline(llm, SqliteDatabase(DATABASE_PATH), JsonlAuditLog(LOG_PATH), summarise)
