from config import client, GROQ_MODEL


def test_groq_connection():
    response = client.chat.completions.create(
        model=GROQ_MODEL,
        messages=[
            {
                "role": "user",
                "content": "Reply with: Groq connection successful."
            }
        ],
        temperature=0
    )

    print("Model:", GROQ_MODEL)
    print("Response:", response.choices[0].message.content)


if __name__ == "__main__":
    test_groq_connection()
