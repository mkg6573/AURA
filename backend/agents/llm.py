import os
from functools import lru_cache

from dotenv import load_dotenv
from groq import APIError
from langchain_core.exceptions import OutputParserException
from langchain_groq import ChatGroq
from pydantic import ValidationError

load_dotenv()


class ModelUnavailable(RuntimeError):
    pass


@lru_cache
def get_structured_model(schema, method):
    if not os.getenv("GROQ_API_KEY"):
        raise ModelUnavailable("Set GROQ_API_KEY to enable AI planning and reflection.")
    llm = ChatGroq(
        model=os.getenv("GROQ_MODEL", "openai/gpt-oss-120b"),
        temperature=0, timeout=20, max_retries=1,
    )
    return llm.with_structured_output(schema, method=method)


def invoke_structured(schema, prompt, method="function_calling"):
    try:
        result = get_structured_model(schema, method).invoke(prompt)
        if result is None:
            raise ModelUnavailable("The model returned no structured response. Please retry.")
        return result
    except (APIError, OutputParserException, ValidationError) as error:
        raise ModelUnavailable("The model could not produce a response. Please retry.") from error
