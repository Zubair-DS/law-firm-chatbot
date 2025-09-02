"""
Text extraction utilities for various document types.
"""

import asyncio
from io import BytesIO
from typing import Optional

import fitz  # PyMuPDF
import pdfplumber
import requests
from bs4 import BeautifulSoup
from docx import Document

from app.core.exceptions import TextExtractionError
from app.core.logging import get_logger

logger = get_logger(__name__)


def extract_text_from_pdf(file_content: bytes) -> str:
    """
    Extract text from PDF file using multiple methods.
    
    Args:
        file_content: PDF file content as bytes
        
    Returns:
        Extracted text
    """
    try:
        # Try with PyMuPDF first (faster)
        try:
            doc = fitz.open(stream=file_content, filetype="pdf")
            text_parts = []
            
            for page_num in range(doc.page_count):
                page = doc[page_num]
                text = page.get_text()
                if text.strip():
                    text_parts.append(text)
            
            doc.close()
            
            extracted_text = "\n".join(text_parts)
            if extracted_text.strip():
                logger.info(f"Extracted {len(extracted_text)} characters using PyMuPDF")
                return extracted_text
                
        except Exception as e:
            logger.warning(f"PyMuPDF extraction failed: {str(e)}, trying pdfplumber")
        
        # Fallback to pdfplumber (better for complex layouts)
        try:
            with pdfplumber.open(BytesIO(file_content)) as pdf:
                text_parts = []
                
                for page in pdf.pages:
                    text = page.extract_text()
                    if text and text.strip():
                        text_parts.append(text)
                
                extracted_text = "\n".join(text_parts)
                if extracted_text.strip():
                    logger.info(f"Extracted {len(extracted_text)} characters using pdfplumber")
                    return extracted_text
                    
        except Exception as e:
            logger.error(f"pdfplumber extraction failed: {str(e)}")
            raise TextExtractionError("pdf", f"Both PyMuPDF and pdfplumber failed: {str(e)}")
        
        raise TextExtractionError("pdf", "No text could be extracted from PDF")
        
    except Exception as e:
        logger.error(f"PDF text extraction failed: {str(e)}")
        raise TextExtractionError("pdf", str(e))


def extract_text_from_docx(file_content: bytes) -> str:
    """
    Extract text from DOCX file.
    
    Args:
        file_content: DOCX file content as bytes
        
    Returns:
        Extracted text
    """
    try:
        doc = Document(BytesIO(file_content))
        text_parts = []
        
        # Extract text from paragraphs
        for paragraph in doc.paragraphs:
            if paragraph.text.strip():
                text_parts.append(paragraph.text)
        
        # Extract text from tables
        for table in doc.tables:
            for row in table.rows:
                row_text = []
                for cell in row.cells:
                    if cell.text.strip():
                        row_text.append(cell.text)
                if row_text:
                    text_parts.append(" | ".join(row_text))
        
        extracted_text = "\n".join(text_parts)
        
        if not extracted_text.strip():
            raise TextExtractionError("docx", "No text found in DOCX file")
        
        logger.info(f"Extracted {len(extracted_text)} characters from DOCX")
        return extracted_text
        
    except Exception as e:
        logger.error(f"DOCX text extraction failed: {str(e)}")
        raise TextExtractionError("docx", str(e))


def extract_text_from_doc(file_content: bytes) -> str:
    """
    Extract text from DOC file.
    
    Note: This is a simplified implementation. For full DOC support,
    consider using python-docx2txt or antiword with subprocess.
    
    Args:
        file_content: DOC file content as bytes
        
    Returns:
        Extracted text
    """
    try:
        # For now, we'll return an error since proper DOC extraction
        # requires additional dependencies
        raise TextExtractionError(
            "doc", 
            "DOC file extraction not fully implemented. Please convert to DOCX format."
        )
        
    except Exception as e:
        logger.error(f"DOC text extraction failed: {str(e)}")
        raise TextExtractionError("doc", str(e))


async def extract_text_from_url(url: str, timeout: int = 30) -> str:
    """
    Extract text from a web page URL.
    
    Args:
        url: URL to extract text from
        timeout: Request timeout in seconds
        
    Returns:
        Extracted text
    """
    try:
        # Make HTTP request
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        
        # Run in thread pool to avoid blocking
        loop = asyncio.get_event_loop()
        response = await loop.run_in_executor(
            None,
            lambda: requests.get(url, headers=headers, timeout=timeout)
        )
        
        response.raise_for_status()
        
        # Parse HTML content
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Remove script and style elements
        for script in soup(["script", "style"]):
            script.decompose()
        
        # Extract text from common content areas
        content_selectors = [
            'main',
            'article',
            '.content',
            '#content',
            '.post-content',
            '.entry-content',
            'body'
        ]
        
        extracted_text = ""
        
        for selector in content_selectors:
            elements = soup.select(selector)
            if elements:
                for element in elements:
                    text = element.get_text(separator=' ', strip=True)
                    if text and len(text) > 100:  # Only use substantial content
                        extracted_text = text
                        break
                if extracted_text:
                    break
        
        # Fallback to body text if no specific content found
        if not extracted_text:
            body = soup.find('body')
            if body:
                extracted_text = body.get_text(separator=' ', strip=True)
        
        # Final fallback to all text
        if not extracted_text:
            extracted_text = soup.get_text(separator=' ', strip=True)
        
        # Clean up the text
        lines = [line.strip() for line in extracted_text.split('\n') if line.strip()]
        extracted_text = '\n'.join(lines)
        
        if not extracted_text.strip():
            raise TextExtractionError("url", f"No text content found at {url}")
        
        logger.info(f"Extracted {len(extracted_text)} characters from URL: {url}")
        return extracted_text
        
    except requests.RequestException as e:
        logger.error(f"Failed to fetch URL {url}: {str(e)}")
        raise TextExtractionError("url", f"Failed to fetch URL: {str(e)}")
    except Exception as e:
        logger.error(f"URL text extraction failed for {url}: {str(e)}")
        raise TextExtractionError("url", str(e))


def extract_text_from_file(file_content: bytes, file_type: str) -> str:
    """
    Extract text from file based on its type.
    
    Args:
        file_content: File content as bytes
        file_type: File extension/type
        
    Returns:
        Extracted text
    """
    file_type = file_type.lower()
    
    if file_type == "pdf":
        return extract_text_from_pdf(file_content)
    elif file_type == "docx":
        return extract_text_from_docx(file_content)
    elif file_type == "doc":
        return extract_text_from_doc(file_content)
    else:
        raise TextExtractionError(
            file_type, 
            f"Unsupported file type: {file_type}"
        )


def clean_extracted_text(text: str) -> str:
    """
    Clean and normalize extracted text.
    
    Args:
        text: Raw extracted text
        
    Returns:
        Cleaned text
    """
    if not text:
        return ""
    
    # Remove excessive whitespace
    lines = []
    for line in text.split('\n'):
        line = line.strip()
        if line:
            lines.append(line)
    
    # Join lines and normalize spacing
    cleaned_text = '\n'.join(lines)
    
    # Remove multiple consecutive spaces
    import re
    cleaned_text = re.sub(r' +', ' ', cleaned_text)
    
    return cleaned_text
