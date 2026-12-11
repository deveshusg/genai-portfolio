"""The RAG pipeline from the notebook as reusable functions.

PDF text -> fixed-size chunks -> MiniLM embeddings -> FAISS (L2) -> top-k chunks
-> gpt-4o-mini answers from those chunks only.
"""

from pathlib import Path

EMBEDDING_MODEL = "all-MiniLM-L6-v2"
ANSWER_MODEL = "gpt-4o-mini"
DEFAULT_PDF = Path(__file__).resolve().parent.parent / "data" / "awl_annual_report_fy2024_25.pdf"

PROMPT_TEMPLATE = """
Answer the question using ONLY
the provided context.

Context:

{context}

Question:

{question}
"""


def extract_text(pdf_path):
    from pypdf import PdfReader

    reader = PdfReader(str(pdf_path))
    return "".join(page.extract_text() or "" for page in reader.pages)


def chunk_text(text, chunk_size=1000):
    """Split text into consecutive, non-overlapping windows of chunk_size characters."""
    return [text[i : i + chunk_size] for i in range(0, len(text), chunk_size)]


def build_prompt(context_chunks, question):
    context = "".join(chunk + "\n\n" for chunk in context_chunks)
    return PROMPT_TEMPLATE.format(context=context, question=question)


class AnnualReportRAG:
    """Embeds the chunks once, then answers questions against them."""

    def __init__(self, chunks, embedding_model=None):
        import faiss

        if embedding_model is None:
            from sentence_transformers import SentenceTransformer

            embedding_model = SentenceTransformer(EMBEDDING_MODEL)

        self.chunks = chunks
        self.embedding_model = embedding_model
        embeddings = embedding_model.encode(chunks, convert_to_numpy=True)
        self.index = faiss.IndexFlatL2(embeddings.shape[1])
        self.index.add(embeddings)

    @classmethod
    def from_pdf(cls, pdf_path=DEFAULT_PDF, chunk_size=1000, embedding_model=None):
        return cls(chunk_text(extract_text(pdf_path), chunk_size), embedding_model)

    def retrieve(self, question, k=3):
        """Return the k chunks closest to the question."""
        query = self.embedding_model.encode([question])
        _, indices = self.index.search(query, k)
        return [self.chunks[i] for i in indices[0]]

    def answer(self, question, client, k=3, model=ANSWER_MODEL):
        """Retrieve context and ask the LLM. Returns (answer, retrieved_chunks)."""
        retrieved = self.retrieve(question, k)
        response = client.chat.completions.create(
            model=model,
            temperature=0,
            messages=[{"role": "user", "content": build_prompt(retrieved, question)}],
        )
        return response.choices[0].message.content, retrieved
