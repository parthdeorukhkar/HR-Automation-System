import PyPDF2
import docx
import io

class ResumeParser:
    @staticmethod
    def extract_text_from_pdf(file_bytes):
        try:
            pdf_file = io.BytesIO(file_bytes)
            pdf_reader = PyPDF2.PdfReader(pdf_file)
            text = ""
            for page in pdf_reader.pages:
                text += page.extract_text()
            return text
        except Exception as e:
            return f"Error parsing PDF: {str(e)}"
    
    @staticmethod
    def extract_text_from_docx(file_bytes):
        try:
            doc_file = io.BytesIO(file_bytes)
            doc = docx.Document(doc_file)
            text = ""
            for paragraph in doc.paragraphs:
                text += paragraph.text + "\n"
            return text
        except Exception as e:
            return f"Error parsing DOCX: {str(e)}"
    
    @staticmethod
    def extract_text_from_file(uploaded_file):
        if uploaded_file.type == "application/pdf":
            return ResumeParser.extract_text_from_pdf(uploaded_file.read())
        elif uploaded_file.type == "application/vnd.openxmlformats-officedocument.wordprocessingml.document":
            return ResumeParser.extract_text_from_docx(uploaded_file.read())
        else:
            return "Unsupported file format"