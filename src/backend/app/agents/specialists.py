from ..db.summaries.summary_repo import SummaryRepo

def build_vocab_input(
    word: str,
    passage: str | None = None
) -> str:
    try:
        input_str_list: list[str] = []
        cleaned_word: str = word.strip()

        if not cleaned_word:
            raise ValueError("word must be not-empty string")
        
        if cleaned_word:
            input_str_list.append(f"word: {cleaned_word}")

        if passage and passage.strip():
            input_str_list.append(f"passage: {passage}")

        input_str: str = "\n".join(input_str_list)

        return input_str
    except Exception as e:
        print("Error: ", e)
        return ""

def build_summary_input(
    passage: str,
    book_id: str | None = None,
    page: int | None = None,
    chapter: str | None = None,
) -> str:
    try:
        cleaned_passage = passage.strip()
        if not cleaned_passage:
            raise ValueError("passage must be a non-empty string")

        lines: list[str] = []
        if book_id and book_id.strip():
            lines.append(f"book_id: {book_id.strip()}")
        if page is not None:
            lines.append(f"page: {page}")
        if chapter and chapter.strip():
            lines.append(f"chapter: {chapter.strip()}")

        lines.append(f"page_text:\n{cleaned_passage}")
        return "\n".join(lines)
    except Exception as e:
        print("Error:", e)
        return ""

def build_word_grab_input(
        passage: str
):
    try:
        cleaned_passage: str = passage.strip()

        if not cleaned_passage:
            raise ValueError("passage must be not-empty string")

        return cleaned_passage
    except Exception as e:
        print("Error: ", e)
        return ""

def build_concept_input(
    prompt: str,
    summary_repo: SummaryRepo,
    limit: int = 5
) -> str:
    try:
        cleaned_passage = prompt.strip()

        if not cleaned_passage:
            raise ValueError("Passage must not be empty.")

        context = summary_repo.search_summaries(
            query=cleaned_passage,
            limit=limit
        )

        related_summaries = [
            data["summary"]
            for data in context
            if data.get("summary")
        ]

        refined_context = "\n\n".join(related_summaries)

        refined_prompt = f"""
        Passage:
        {cleaned_passage}

        Related Context:
        {refined_context if refined_context else "No related context found."}
        """.strip()

        return refined_prompt

    except Exception as e:
        print(f"[ERROR] Failed to build concept input: {e}")
        return ""