import os
import docx
import pdfplumber
from PIL import Image

class DocumentLoader:
    @staticmethod
    def load_file(file_path: str) -> str:
        ext = os.path.splitext(file_path)[1].lower()[1:]
        
        if ext == 'pdf':
            return DocumentLoader._load_pdf(file_path)
        elif ext == 'docx':
            return DocumentLoader._load_docx(file_path)
        elif ext == 'txt':
            return DocumentLoader._load_txt(file_path)
        elif ext in ['png', 'jpg', 'jpeg']:
            return DocumentLoader._load_image(file_path)
        else:
            raise ValueError(f"Unsupported file type: {ext}")
    
    @staticmethod
    def _load_pdf(file_path: str) -> str:
        text = ""
        with pdfplumber.open(file_path) as pdf:
            for page in pdf.pages:
                text += page.extract_text() + "\n"
        return text
    
    @staticmethod
    def _load_docx(file_path: str) -> str:
        doc = docx.Document(file_path)
        return "\n".join([para.text for para in doc.paragraphs])
    
    @staticmethod
    def _load_txt(file_path: str) -> str:
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
            return f.read()
    
    @staticmethod
    def _load_image(file_path: str) -> str:
        try:
            img = Image.open(file_path)
            return f"Image file: {os.path.basename(file_path)}, Size: {img.size}, Format: {img.format}"
        except Exception as e:
            return f"Failed to read image: {str(e)}"
    
    @staticmethod
    def chunk_text(text: str, chunk_size: int = 500, chunk_overlap: int = 50) -> list:
        chunks = []
        start = 0
        text_length = len(text)
        
        while start < text_length:
            end = start + chunk_size
            if end < text_length:
                last_period = text.rfind('.', start, end)
                if last_period > start + chunk_overlap:
                    end = last_period + 1
                else:
                    last_newline = text.rfind('\n', start, end)
                    if last_newline > start + chunk_overlap:
                        end = last_newline + 1
            chunks.append(text[start:end].strip())
            start = end - chunk_overlap
        
        return [chunk for chunk in chunks if chunk]
