import re
import logging
from pathlib import Path
import PyPDF2

logger = logging.getLogger(__name__)


class DocumentProcessor:
    def __init__(self, chunk_size: int = 512, chunk_overlap: int = 50):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap

    def read_document(self, file_path: str) -> str:
        path = Path(file_path)
        extension = path.suffix.lower()

        if extension == ".pdf":
            return self._read_pdf(file_path)
        elif extension == ".txt":
            return self._read_txt(file_path)
        else:
            raise ValueError(f"Unsupported file format: {extension}")

    def _read_pdf(self, file_path: str) -> str:
        text = ""
        try:
            with open(file_path, "rb") as f:
                reader = PyPDF2.PdfReader(f)
                for page_num, page in enumerate(reader.pages):
                    page_text = page.extract_text()
                    if page_text:
                        text += f"\n[Page {page_num + 1}]\n{page_text}"
        except Exception as e:
            logger.error(f"Error reading PDF {file_path}: {e}")
            raise
        return text

    def _read_txt(self, file_path: str) -> str:
        try:
            with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                return f.read()
        except Exception as e:
            logger.error(f"Error reading TXT {file_path}: {e}")
            raise

    def clean_text(self, text: str) -> str:
        text = re.sub(r'\n{3,}', '\n\n', text)
        text = re.sub(r' {2,}', ' ', text)
        text = text.strip()
        return text

    def chunk_text(self, text: str) -> list[str]:
        text = self.clean_text(text)
        words = text.split()
        chunks = []

        start = 0
        while start < len(words):
            end = start + self.chunk_size
            chunk = " ".join(words[start:end])
            if chunk.strip():
                chunks.append(chunk)
            start += self.chunk_size - self.chunk_overlap

        logger.info(f"Created {len(chunks)} chunks from {len(words)} words")
        return chunks

    def process_document(self, file_path: str) -> list[str]:
        raw_text = self.read_document(file_path)
        chunks = self.chunk_text(raw_text)
        return chunks