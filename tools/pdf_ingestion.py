"""
PDF Ingestion Tool - Extract and chunk PDF documents for RAG

Handles PDF parsing, text chunking, and vector store ingestion.
"""

import os
from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field
import uuid

# PDF parsing
try:
    import pypdf
    PYPDF_AVAILABLE = True
except ImportError:
    PYPDF_AVAILABLE = False

try:
    from langchain.text_splitter import RecursiveCharacterTextSplitter
    LANGCHAIN_AVAILABLE = True
except ImportError:
    LANGCHAIN_AVAILABLE = False

from tools.vector_store import VectorStore, Document


class ChunkMetadata(BaseModel):
    """Metadata for a text chunk."""
    source_file: str
    page_number: int
    chunk_index: int
    course_id: Optional[str] = None
    course_name: Optional[str] = None
    material_id: Optional[str] = None
    material_type: Optional[str] = None


class PDFIngestionResult(BaseModel):
    """Result of PDF ingestion."""
    success: bool
    file_name: str
    total_pages: int
    total_chunks: int
    chunk_ids: List[str]
    error: Optional[str] = None


class SimpleTextSplitter:
    """Simple text splitter if langchain not available."""
    
    def __init__(self, chunk_size: int = 1000, chunk_overlap: int = 200):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
    
    def split_text(self, text: str) -> List[str]:
        """Split text into chunks."""
        chunks = []
        start = 0
        while start < len(text):
            end = start + self.chunk_size
            chunk = text[start:end]
            
            # Try to break at sentence boundary
            if end < len(text):
                last_period = chunk.rfind('.')
                last_newline = chunk.rfind('\n')
                break_point = max(last_period, last_newline)
                if break_point > self.chunk_size // 2:
                    chunk = text[start:start + break_point + 1]
                    end = start + break_point + 1
            
            chunks.append(chunk.strip())
            start = end - self.chunk_overlap
        
        return [c for c in chunks if c]


class PDFIngestionTool:
    """
    Tool for ingesting PDF documents into the vector store.
    
    Example:
        >>> tool = PDFIngestionTool()
        >>> result = tool.ingest_pdf(
        ...     file_path="/path/to/document.pdf",
        ...     course_id="course123",
        ...     course_name="Machine Learning"
        ... )
        >>> print(f"Ingested {result.total_chunks} chunks")
    """
    
    def __init__(
        self,
        chunk_size: int = 1000,
        chunk_overlap: int = 200,
        collection_name: str = "study_buddy_docs"
    ):
        """
        Initialize PDF ingestion tool.
        
        Args:
            chunk_size: Size of text chunks
            chunk_overlap: Overlap between chunks
            collection_name: Vector store collection name
        """
        if not PYPDF_AVAILABLE:
            raise ImportError("pypdf is required. Install with: pip install pypdf")
        
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self.vector_store = VectorStore(collection_name=collection_name)
        
        # Use langchain splitter if available, otherwise simple splitter
        if LANGCHAIN_AVAILABLE:
            self.text_splitter = RecursiveCharacterTextSplitter(
                chunk_size=chunk_size,
                chunk_overlap=chunk_overlap,
                separators=["\n\n", "\n", ". ", " ", ""]
            )
        else:
            self.text_splitter = SimpleTextSplitter(
                chunk_size=chunk_size,
                chunk_overlap=chunk_overlap
            )
    
    def extract_text_from_pdf(self, file_path: str) -> Dict[int, str]:
        """
        Extract text from PDF file.
        
        Args:
            file_path: Path to PDF file
        
        Returns:
            Dict mapping page numbers to text
        """
        pages = {}
        with open(file_path, 'rb') as f:
            pdf = pypdf.PdfReader(f)
            for i, page in enumerate(pdf.pages):
                text = page.extract_text() or ""
                if text.strip():
                    pages[i + 1] = text
        return pages
    
    def ingest_pdf(
        self,
        file_path: str,
        course_id: Optional[str] = None,
        course_name: Optional[str] = None,
        material_id: Optional[str] = None,
        material_type: str = "pdf"
    ) -> PDFIngestionResult:
        """
        Ingest a PDF file into the vector store.
        
        Args:
            file_path: Path to PDF file
            course_id: Associated course ID
            course_name: Associated course name
            material_id: Material ID in database
            material_type: Type of material (pdf, notes, etc.)
        
        Returns:
            PDFIngestionResult with ingestion stats
        """
        try:
            file_name = os.path.basename(file_path)
            
            # Extract text from PDF
            pages = self.extract_text_from_pdf(file_path)
            
            if not pages:
                return PDFIngestionResult(
                    success=False,
                    file_name=file_name,
                    total_pages=0,
                    total_chunks=0,
                    chunk_ids=[],
                    error="No text could be extracted from PDF"
                )
            
            # Chunk and create documents
            documents = []
            chunk_index = 0
            
            for page_num, text in pages.items():
                # Split page text into chunks
                if LANGCHAIN_AVAILABLE:
                    chunks = self.text_splitter.split_text(text)
                else:
                    chunks = self.text_splitter.split_text(text)
                
                for chunk in chunks:
                    if chunk.strip():
                        doc = Document(
                            id=f"{material_id or file_name}_{page_num}_{chunk_index}",
                            text=chunk,
                            metadata={
                                "source_file": file_name,
                                "page_number": page_num,
                                "chunk_index": chunk_index,
                                "course_id": course_id,
                                "course_name": course_name,
                                "material_id": material_id,
                                "material_type": material_type
                            }
                        )
                        documents.append(doc)
                        chunk_index += 1
            
            # Add documents to vector store
            chunk_ids = self.vector_store.add_documents(documents)
            
            return PDFIngestionResult(
                success=True,
                file_name=file_name,
                total_pages=len(pages),
                total_chunks=len(chunk_ids),
                chunk_ids=chunk_ids
            )
        
        except Exception as e:
            return PDFIngestionResult(
                success=False,
                file_name=os.path.basename(file_path),
                total_pages=0,
                total_chunks=0,
                chunk_ids=[],
                error=str(e)
            )
    
    def delete_material(self, material_id: str) -> int:
        """Delete all chunks for a material."""
        return self.vector_store.delete_by_metadata({"material_id": material_id})
    
    def delete_course_materials(self, course_id: str) -> int:
        """Delete all chunks for a course."""
        return self.vector_store.delete_by_metadata({"course_id": course_id})


# Convenience function
def ingest_uploaded_pdf(
    file_path: str,
    course_id: str,
    course_name: str,
    material_id: str
) -> PDFIngestionResult:
    """Quick function to ingest an uploaded PDF."""
    tool = PDFIngestionTool()
    return tool.ingest_pdf(
        file_path=file_path,
        course_id=course_id,
        course_name=course_name,
        material_id=material_id
    )
