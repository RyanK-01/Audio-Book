import os
import PyPDF2
from docx import Document
from pptx import Presentation

class BaseLoader:
    def loader(self, file_path):
        raise NotImplementedError

class WordLoader(BaseLoader):
    def loader(self, file_path):
        docx = Document(file_path)
        all_text = [para.text for para in docx.paragraphs if para.text.strip()]
        return [{'text': '\n'.join(all_text)}]

class PPTLoader(BaseLoader):
    def loader(self, file_path):
        pptx = Presentation(file_path)
        slides_content = []
        for i, slide in enumerate(pptx.slides, start=1):
            slide_text = []
            for shape in slide.shapes:
                # 1. Handle Text Boxes and AutoShapes
                if hasattr(shape, "text") and shape.text.strip():
                    slide_text.append(shape.text)

                # 2. Handle Tables
                elif shape.has_table:
                    table_data = []
                    for row in shape.table.rows:
                        row_text = [cell.text_frame.text.strip() for cell in row.cells]
                        table_data.append(" | ".join(row_text))
                    slide_text.append("\n".join(table_data))

            if slide_text:
                slides_content.append({'page': f'Slide {i}', 'text': '\n'.join(slide_text)})
        return slides_content

class TxtLoader(BaseLoader):
    def loader(self, file_path):
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
            return [{'page': 'Full text', 'text': f.read()}]

class PdfLoader(BaseLoader):
    def loader(self, pdf_path):
        pages = []
        with open(pdf_path, 'rb') as f:
            reader = PyPDF2.PdfReader(f)
            for i, page in enumerate(reader.pages, start=1):
                text = page.extract_text()
                if text and text.strip():
                    pages.append({'page': f'Page {i}', 'text': text})
        return pages

def detect_file_type(file_name):
    ext = os.path.splitext(file_name)[1].lower()
    if ext == '.docx': return WordLoader().loader(file_name)
    elif ext in ['.pptx', '.ppt']: return PPTLoader().loader(file_name)
    elif ext == '.txt': return TxtLoader().loader(file_name)
    else: return PdfLoader().loader(file_name)