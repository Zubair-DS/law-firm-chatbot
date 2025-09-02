"""
Text chunking utilities for splitting documents into manageable pieces.
"""

import re
from typing import List

from app.core.logging import get_logger

logger = get_logger(__name__)


def chunk_text(
    text: str, 
    chunk_size: int = 800, 
    overlap_size: int = 100,
    min_chunk_size: int = 50
) -> List[str]:
    """
    Split text into chunks with overlap.
    
    Args:
        text: Text to chunk
        chunk_size: Target size for each chunk (in tokens/characters)
        overlap_size: Number of overlapping tokens/characters
        min_chunk_size: Minimum size for a valid chunk
        
    Returns:
        List of text chunks
    """
    if not text or not text.strip():
        return []
    
    # Clean the text
    text = text.strip()
    
    # If text is smaller than chunk size, return as single chunk
    if len(text) <= chunk_size:
        return [text] if len(text) >= min_chunk_size else []
    
    chunks = []
    
    # Try to split by paragraphs first
    paragraphs = split_by_paragraphs(text)
    
    current_chunk = ""
    
    for paragraph in paragraphs:
        # If adding this paragraph would exceed chunk size
        if len(current_chunk) + len(paragraph) > chunk_size:
            # Save current chunk if it's not empty
            if current_chunk.strip() and len(current_chunk.strip()) >= min_chunk_size:
                chunks.append(current_chunk.strip())
            
            # Start new chunk
            if len(paragraph) <= chunk_size:
                current_chunk = paragraph
            else:
                # Paragraph is too long, split it further
                para_chunks = split_large_paragraph(paragraph, chunk_size, overlap_size, min_chunk_size)
                chunks.extend(para_chunks[:-1])  # Add all but last chunk
                current_chunk = para_chunks[-1] if para_chunks else ""
        else:
            # Add paragraph to current chunk
            if current_chunk:
                current_chunk += "\n\n" + paragraph
            else:
                current_chunk = paragraph
    
    # Add final chunk
    if current_chunk.strip() and len(current_chunk.strip()) >= min_chunk_size:
        chunks.append(current_chunk.strip())
    
    # Apply overlap between chunks
    if overlap_size > 0 and len(chunks) > 1:
        chunks = apply_overlap(chunks, overlap_size)
    
    logger.info(f"Split text into {len(chunks)} chunks")
    return chunks


def split_by_paragraphs(text: str) -> List[str]:
    """
    Split text by paragraphs, preserving structure.
    
    Args:
        text: Input text
        
    Returns:
        List of paragraphs
    """
    # Split by double newlines (paragraph breaks)
    paragraphs = re.split(r'\n\s*\n', text)
    
    # Clean up paragraphs
    cleaned_paragraphs = []
    for para in paragraphs:
        para = para.strip()
        if para:
            # Normalize whitespace within paragraph
            para = re.sub(r'\s+', ' ', para)
            cleaned_paragraphs.append(para)
    
    return cleaned_paragraphs


def split_large_paragraph(
    paragraph: str, 
    chunk_size: int, 
    overlap_size: int,
    min_chunk_size: int
) -> List[str]:
    """
    Split a large paragraph into smaller chunks.
    
    Args:
        paragraph: Paragraph to split
        chunk_size: Target chunk size
        overlap_size: Overlap between chunks
        min_chunk_size: Minimum chunk size
        
    Returns:
        List of paragraph chunks
    """
    if len(paragraph) <= chunk_size:
        return [paragraph]
    
    # Try to split by sentences first
    sentences = split_by_sentences(paragraph)
    
    chunks = []
    current_chunk = ""
    
    for sentence in sentences:
        # If adding this sentence would exceed chunk size
        if len(current_chunk) + len(sentence) > chunk_size:
            # Save current chunk if it's not empty
            if current_chunk.strip() and len(current_chunk.strip()) >= min_chunk_size:
                chunks.append(current_chunk.strip())
            
            # Start new chunk
            if len(sentence) <= chunk_size:
                current_chunk = sentence
            else:
                # Sentence is too long, split by character count
                sentence_chunks = split_by_characters(sentence, chunk_size, overlap_size, min_chunk_size)
                chunks.extend(sentence_chunks[:-1])  # Add all but last chunk
                current_chunk = sentence_chunks[-1] if sentence_chunks else ""
        else:
            # Add sentence to current chunk
            if current_chunk:
                current_chunk += " " + sentence
            else:
                current_chunk = sentence
    
    # Add final chunk
    if current_chunk.strip() and len(current_chunk.strip()) >= min_chunk_size:
        chunks.append(current_chunk.strip())
    
    return chunks


def split_by_sentences(text: str) -> List[str]:
    """
    Split text by sentences using simple heuristics.
    
    Args:
        text: Input text
        
    Returns:
        List of sentences
    """
    # Simple sentence splitting using regex
    # This is a basic implementation - for production, consider using NLTK or spaCy
    sentence_endings = r'[.!?]+(?:\s+|$)'
    sentences = re.split(sentence_endings, text)
    
    # Clean up sentences
    cleaned_sentences = []
    for sentence in sentences:
        sentence = sentence.strip()
        if sentence:
            cleaned_sentences.append(sentence)
    
    return cleaned_sentences


def split_by_characters(
    text: str, 
    chunk_size: int, 
    overlap_size: int,
    min_chunk_size: int
) -> List[str]:
    """
    Split text by character count as a last resort.
    
    Args:
        text: Text to split
        chunk_size: Target chunk size
        overlap_size: Overlap between chunks
        min_chunk_size: Minimum chunk size
        
    Returns:
        List of character-based chunks
    """
    if len(text) <= chunk_size:
        return [text] if len(text) >= min_chunk_size else []
    
    chunks = []
    start = 0
    
    while start < len(text):
        # Calculate end position
        end = start + chunk_size
        if end > len(text):
            end = len(text)
        
        # Try to break at word boundary
        chunk = text[start:end]
        
        # If not at the end, try to break at last space
        if end < len(text):
            last_space = chunk.rfind(' ')
            if last_space > chunk_size // 2:  # Only break if space is in latter half
                end = start + last_space
                chunk = text[start:end]
        
        # Add chunk if it meets minimum size
        if len(chunk.strip()) >= min_chunk_size:
            chunks.append(chunk.strip())
        
        # Move start position (accounting for overlap)
        start = end - overlap_size
        
        # Ensure we make progress
        if start >= end:
            start = end
    
    return chunks


def apply_overlap(chunks: List[str], overlap_size: int) -> List[str]:
    """
    Apply overlap between consecutive chunks.
    
    Args:
        chunks: List of chunks
        overlap_size: Size of overlap
        
    Returns:
        List of chunks with overlap applied
    """
    if len(chunks) <= 1 or overlap_size <= 0:
        return chunks
    
    overlapped_chunks = [chunks[0]]  # First chunk remains unchanged
    
    for i in range(1, len(chunks)):
        current_chunk = chunks[i]
        previous_chunk = chunks[i - 1]
        
        # Get overlap from previous chunk
        if len(previous_chunk) >= overlap_size:
            overlap_text = previous_chunk[-overlap_size:]
            
            # Try to break at word boundary
            space_index = overlap_text.find(' ')
            if space_index > 0:
                overlap_text = overlap_text[space_index + 1:]
            
            # Combine overlap with current chunk
            overlapped_chunk = overlap_text + " " + current_chunk
        else:
            overlapped_chunk = current_chunk
        
        overlapped_chunks.append(overlapped_chunk)
    
    return overlapped_chunks


def get_chunk_statistics(chunks: List[str]) -> dict:
    """
    Get statistics about the chunks.
    
    Args:
        chunks: List of text chunks
        
    Returns:
        Dictionary with chunk statistics
    """
    if not chunks:
        return {
            "total_chunks": 0,
            "total_characters": 0,
            "avg_chunk_size": 0,
            "min_chunk_size": 0,
            "max_chunk_size": 0
        }
    
    chunk_sizes = [len(chunk) for chunk in chunks]
    
    return {
        "total_chunks": len(chunks),
        "total_characters": sum(chunk_sizes),
        "avg_chunk_size": sum(chunk_sizes) / len(chunk_sizes),
        "min_chunk_size": min(chunk_sizes),
        "max_chunk_size": max(chunk_sizes)
    }
