"""API routes for knowledge management."""
from typing import Any, Dict, List

from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from pydantic import BaseModel

from src.shared.domain.exceptions import AppException
from src.shared.infrastructure import OpenAIClient, get_db
from src.shared.utils import get_logger
from .domain.entities import KnowledgeChunk, KnowledgeSearchResult
from .infrastructure.repository import KnowledgeRepository
from .use_cases import IngestKnowledgeUseCase, SearchKnowledgeUseCase

logger = get_logger(__name__)
router = APIRouter(prefix="/api/knowledge", tags=["knowledge"])


# Request/Response Models
class IngestRequest(BaseModel):
    """Request model for ingesting text."""
    content: str
    metadata: Dict[str, Any] = {}
    chunk_size: int = 500


class IngestResponse(BaseModel):
    """Response model for ingest operation."""
    success: bool
    chunks_created: int
    message: str


class SearchRequest(BaseModel):
    """Request model for searching knowledge."""
    query: str
    top_k: int = 3
    threshold: float = 0.7


class SearchResponse(BaseModel):
    """Response model for search operation."""
    results: List[Dict[str, Any]]
    count: int


# Dependency injection
async def get_ingest_use_case(db=Depends(get_db)):
    """Get ingest knowledge use case."""
    async with db as session:
        repository = KnowledgeRepository(session)
        embedding_client = OpenAIClient()
        yield IngestKnowledgeUseCase(repository, embedding_client)


async def get_search_use_case(db=Depends(get_db)):
    """Get search knowledge use case."""
    async with db as session:
        repository = KnowledgeRepository(session)
        embedding_client = OpenAIClient()
        yield SearchKnowledgeUseCase(repository, embedding_client)


# API Endpoints
@router.post("/ingest", response_model=IngestResponse)
async def ingest_knowledge(
    request: IngestRequest,
    use_case: IngestKnowledgeUseCase = Depends(get_ingest_use_case),
):
    """Ingest text content into knowledge base.
    
    Args:
        request: Ingest request with content and metadata
        use_case: Injected use case
        
    Returns:
        Ingest response with number of chunks created
    """
    try:
        logger.info(f"Ingesting knowledge: {len(request.content)} characters")
        
        chunks = await use_case.execute(
            content=request.content,
            metadata=request.metadata,
            chunk_size=request.chunk_size,
        )
        
        return IngestResponse(
            success=True,
            chunks_created=len(chunks),
            message=f"Successfully ingested {len(chunks)} chunks",
        )
        
    except AppException as e:
        logger.error(f"Failed to ingest knowledge: {e.message}")
        raise HTTPException(status_code=400, detail=e.message)
    except Exception as e:
        logger.error(f"Unexpected error during ingestion: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.post("/upload", response_model=IngestResponse)
async def upload_file(
    file: UploadFile = File(...),
    use_case: IngestKnowledgeUseCase = Depends(get_ingest_use_case),
):
    """Upload and ingest a text file into knowledge base.
    
    Args:
        file: Uploaded text file
        use_case: Injected use case
        
    Returns:
        Ingest response with number of chunks created
    """
    try:
        # Read file content
        content = await file.read()
        text = content.decode("utf-8")
        
        logger.info(f"Uploaded file: {file.filename} ({len(text)} characters)")
        
        # Ingest with filename in metadata
        chunks = await use_case.execute(
            content=text,
            metadata={"filename": file.filename, "content_type": file.content_type},
        )
        
        return IngestResponse(
            success=True,
            chunks_created=len(chunks),
            message=f"Successfully ingested {file.filename} ({len(chunks)} chunks)",
        )
        
    except UnicodeDecodeError:
        raise HTTPException(status_code=400, detail="File must be valid UTF-8 text")
    except AppException as e:
        logger.error(f"Failed to upload file: {e.message}")
        raise HTTPException(status_code=400, detail=e.message)
    except Exception as e:
        logger.error(f"Unexpected error during file upload: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.post("/search", response_model=SearchResponse)
async def search_knowledge(
    request: SearchRequest,
    use_case: SearchKnowledgeUseCase = Depends(get_search_use_case),
):
    """Search knowledge base for relevant content.
    
    Args:
        request: Search request with query
        use_case: Injected use case
        
    Returns:
        Search results with similarity scores
    """
    try:
        logger.info(f"Searching knowledge: {request.query}")
        
        results = await use_case.execute(
            query=request.query,
            top_k=request.top_k,
            threshold=request.threshold,
        )
        
        # Format results
        formatted_results = [
            {
                "content": result.chunk.content,
                "similarity": result.similarity,
                "metadata": result.chunk.metadata,
            }
            for result in results
        ]
        
        return SearchResponse(
            results=formatted_results,
            count=len(formatted_results),
        )
        
    except AppException as e:
        logger.error(f"Failed to search knowledge: {e.message}")
        raise HTTPException(status_code=400, detail=e.message)
    except Exception as e:
        logger.error(f"Unexpected error during search: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("/stats")
async def get_knowledge_stats(db=Depends(get_db)):
    """Get knowledge base statistics.
    
    Returns:
        Statistics about the knowledge base
    """
    try:
        async with db as session:
            repository = KnowledgeRepository(session)
            count = await repository.count()
            
            return {
                "total_chunks": count,
                "status": "healthy" if count > 0 else "empty",
            }
            
    except Exception as e:
        logger.error(f"Failed to get stats: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")
