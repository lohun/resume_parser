import PyPDF2
from modules.logger_config import setup_logger

logger = setup_logger('pdf_processor', 'pdf_processing.log')

def extract_pdf_text(filepath):
    """Extract text from a PDF file"""
    logger.info(f"Starting extraction for {filepath}")
    text = ""
    try:
        with open(filepath, 'rb') as file:
            reader = PyPDF2.PdfReader(file)
            if reader.is_encrypted:
                logger.warning(f"PDF {filepath} is encrypted/password-protected.")
                return ""
                
            num_pages = len(reader.pages)
            logger.info(f"PDF has {num_pages} pages")
            
            for i, page in enumerate(reader.pages):
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
                logger.debug(f"Extracted page {i+1}")
                
        if not text.strip():
            logger.warning(f"No text could be extracted from {filepath}. It might be a scanned image.")
            
        logger.info(f"Successfully extracted {len(text)} characters.")
        return text
            
    except Exception as e:
        logger.error(f"Error extracting PDF text: {str(e)}", exc_info=True)
        return ""
