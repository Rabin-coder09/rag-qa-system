from groq import Groq
import logging
from app.config import settings

logger = logging.getLogger(__name__)

client = Groq(api_key=settings.GROQ_API_KEY)


class LLMHandler:
    def generate_answer(self, question: str, context_chunks: list[str]) -> str:
        if not context_chunks:
            return "I could not find relevant information in the uploaded documents to answer your question."

        context = "\n\n---\n\n".join(context_chunks)

        prompt = f"""You are a helpful assistant that answers questions based ONLY on the provided document context.

CONTEXT FROM DOCUMENTS:
{context}

QUESTION: {question}

INSTRUCTIONS:
- Answer based only on the context above
- If the answer is not in the context, say "I cannot find this information in the provided documents"
- Be concise and accurate
- Do not make up information

ANSWER:"""

        try:
            response = client.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=[{"role": "user", "content": prompt}],
                max_tokens=500
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            logger.error(f"LLM generation error: {e}")
            return f"Error generating answer: {str(e)}"


llm_handler = LLMHandler()