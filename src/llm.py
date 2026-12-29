from . import config


def get_llm():
    if config.LLM_PROVIDER == "gemini":
        from langchain_google_genai import ChatGoogleGenerativeAI
        return ChatGoogleGenerativeAI(
            model=config.GEMINI_MODEL,
            google_api_key=config.GEMINI_API_KEY,
            temperature=config.TEMPERATURE,
        )
    from langchain_groq import ChatGroq
    return ChatGroq(
        model=config.GROQ_MODEL,
        api_key=config.GROQ_API_KEY,
        temperature=config.TEMPERATURE,
    )


def structured(schema, system: str, user: str):
    llm = get_llm().with_structured_output(schema)
    return llm.invoke([("system", system), ("human", user)])
