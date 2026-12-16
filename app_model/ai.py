"""AI assistant for questions about the earthquake dataset."""

from openai import OpenAI, OpenAIError

AI_PROVIDER = "groq"
AI_SETTINGS = {
    "groq": {"base_url": "https://api.groq.com/openai/v1", "model": "openai/gpt-oss-20b"},
    "openai": {"base_url": None, "model": "gpt-4o-mini"},
}
SYSTEM_PROMPT = (
    "You are a careful data assistant. Answer using only the supplied dataset summary. "
    "If the summary does not contain the answer, say so instead of guessing. Keep answers short."
)


def build_data_summary(df, sample_rows=5):
    """Turn a DataFrame into a compact summary for the AI model."""
    lines = [f"The dataset has {len(df)} rows and these columns: {', '.join(df.columns)}."]
    numbers = df.select_dtypes("number").drop(columns=["row_id"], errors="ignore")
    if not numbers.empty:
        lines.extend([
            "Numeric columns (count, mean, min, max):",
            numbers.describe().loc[["count", "mean", "min", "max"]].round(2).to_string(),
        ])
    for column in df.select_dtypes(exclude="number").columns:
        if 1 < df[column].nunique() <= 20:
            counts = df[column].value_counts().head(10)
            lines.append(f"Rows per {column}: " + ", ".join(f"{key}: {value}" for key, value in counts.items()))
    lines.extend([f"First {sample_rows} rows:", df.head(sample_rows).to_string(index=False)])
    return "\n".join(lines)


def make_client(api_key):
    settings = AI_SETTINGS[AI_PROVIDER]
    return OpenAI(api_key=api_key, base_url=settings["base_url"])


def ask_ai(question, df, api_key=None, history=None, client=None):
    """Ask one question and return a readable answer or error message."""
    if client is None:
        if not api_key:
            return "No API key found. See the Ask AI page for how to add one."
        try:
            client = make_client(api_key)
        except Exception as error:
            return f"Could not connect to the AI service: {error}"

    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "system", "content": build_data_summary(df)},
    ]
    messages.extend(history or [])
    messages.append({"role": "user", "content": question})
    try:
        response = client.chat.completions.create(
            model=AI_SETTINGS[AI_PROVIDER]["model"], messages=messages, temperature=0.2
        )
    except OpenAIError as error:
        return f"The AI service returned an error: {error}"
    except Exception as error:
        return f"An unexpected AI error occurred: {error}"

    if not getattr(response, "choices", None):
        return "The AI did not return an answer. Please try again."
    answer = response.choices[0].message.content
    return answer.strip() if answer and answer.strip() else "The AI returned an empty response. Please try again."
