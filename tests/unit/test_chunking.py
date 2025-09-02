"""
Unit tests for text chunking utilities.
"""

import pytest

from app.utils.chunking import (
    chunk_text,
    split_by_paragraphs,
    split_by_sentences,
    get_chunk_statistics,
    apply_overlap
)


class TestChunkText:
    """Test cases for text chunking functionality."""
    
    def test_chunk_small_text(self):
        """Test chunking text smaller than chunk size."""
        text = "This is a short text."
        chunks = chunk_text(text, chunk_size=100)
        
        assert len(chunks) == 1
        assert chunks[0] == text
    
    def test_chunk_large_text(self):
        """Test chunking large text."""
        text = "This is a sentence. " * 50  # 50 repetitions
        chunks = chunk_text(text, chunk_size=100, overlap_size=20)
        
        assert len(chunks) > 1
        assert all(len(chunk) <= 150 for chunk in chunks)  # Allow for overlap
    
    def test_chunk_with_paragraphs(self):
        """Test chunking text with paragraphs."""
        text = """
        First paragraph with some content.
        
        Second paragraph with more content.
        
        Third paragraph with additional content.
        """
        chunks = chunk_text(text.strip(), chunk_size=50)
        
        assert len(chunks) >= 1
        assert all(chunk.strip() for chunk in chunks)  # No empty chunks
    
    def test_empty_text(self):
        """Test chunking empty text."""
        chunks = chunk_text("")
        assert chunks == []
        
        chunks = chunk_text("   ")
        assert chunks == []
    
    def test_minimum_chunk_size(self):
        """Test minimum chunk size filtering."""
        text = "Short. Very short. Tiny."
        chunks = chunk_text(text, chunk_size=10, min_chunk_size=15)
        
        # Should filter out chunks smaller than min_chunk_size
        assert all(len(chunk) >= 15 for chunk in chunks)


class TestSplitByParagraphs:
    """Test cases for paragraph splitting."""
    
    def test_split_paragraphs(self):
        """Test splitting text by paragraphs."""
        text = "Para 1.\n\nPara 2.\n\nPara 3."
        paragraphs = split_by_paragraphs(text)
        
        assert len(paragraphs) == 3
        assert paragraphs[0] == "Para 1."
        assert paragraphs[1] == "Para 2."
        assert paragraphs[2] == "Para 3."
    
    def test_no_paragraph_breaks(self):
        """Test text without paragraph breaks."""
        text = "Single paragraph without breaks."
        paragraphs = split_by_paragraphs(text)
        
        assert len(paragraphs) == 1
        assert paragraphs[0] == text


class TestSplitBySentences:
    """Test cases for sentence splitting."""
    
    def test_split_sentences(self):
        """Test splitting text by sentences."""
        text = "First sentence. Second sentence! Third sentence?"
        sentences = split_by_sentences(text)
        
        assert len(sentences) >= 3
        assert "First sentence" in sentences[0]
    
    def test_no_sentence_breaks(self):
        """Test text without sentence breaks."""
        text = "No sentence breaks here"
        sentences = split_by_sentences(text)
        
        assert len(sentences) == 1
        assert sentences[0] == text


class TestApplyOverlap:
    """Test cases for applying overlap between chunks."""
    
    def test_apply_overlap(self):
        """Test applying overlap to chunks."""
        chunks = [
            "First chunk content here",
            "Second chunk content here",
            "Third chunk content here"
        ]
        
        overlapped = apply_overlap(chunks, overlap_size=10)
        
        assert len(overlapped) == len(chunks)
        assert overlapped[0] == chunks[0]  # First chunk unchanged
        assert len(overlapped[1]) > len(chunks[1])  # Has overlap
    
    def test_no_overlap(self):
        """Test with zero overlap."""
        chunks = ["Chunk 1", "Chunk 2", "Chunk 3"]
        overlapped = apply_overlap(chunks, overlap_size=0)
        
        assert overlapped == chunks
    
    def test_single_chunk(self):
        """Test overlap with single chunk."""
        chunks = ["Single chunk"]
        overlapped = apply_overlap(chunks, overlap_size=10)
        
        assert overlapped == chunks


class TestGetChunkStatistics:
    """Test cases for chunk statistics."""
    
    def test_chunk_statistics(self):
        """Test getting chunk statistics."""
        chunks = ["Short", "Medium length", "Very long chunk here"]
        stats = get_chunk_statistics(chunks)
        
        assert stats["total_chunks"] == 3
        assert stats["total_characters"] == sum(len(chunk) for chunk in chunks)
        assert stats["min_chunk_size"] == len("Short")
        assert stats["max_chunk_size"] == len("Very long chunk here")
        assert stats["avg_chunk_size"] > 0
    
    def test_empty_chunks(self):
        """Test statistics for empty chunk list."""
        stats = get_chunk_statistics([])
        
        assert stats["total_chunks"] == 0
        assert stats["total_characters"] == 0
        assert stats["avg_chunk_size"] == 0
