from services.llm_service import get_llm, invoke_llm


def test_llm_connection():
    llm = get_llm()

    response = llm.invoke(
        "Reply with exactly: LLM service working"
    )

    print("Direct LLM:", response.content)


def test_invoke_llm():
    response = invoke_llm(
        "Reply with exactly: Error handling working"
    )

    print("LLM Service:", response.content)


if __name__ == "__main__":
    test_llm_connection()
    test_invoke_llm()
