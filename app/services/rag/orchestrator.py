"""Main RAG Pipeline Orchestrator - Integrates all RAG components"""

import logging
import os
import asyncio
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime
from pathlib import Path

import numpy as np
from groq import Groq

# Import RAG components
from .data_ingestion import get_data_ingestion
from .chunking import get_chunking_strategy
from .embeddings import get_embedding_service
from .vector_database import get_vector_database
from .query_expansion import get_query_expansion
from .prompt_template import get_prompt_template_instance

logger = logging.getLogger(__name__)


class RAGOrchestrator:
    """Orchestrates the complete RAG pipeline"""
    
    def __init__(self, data_folder: str = "data", groq_api_key: str = None):
        """
        Initialize RAG Orchestrator
        
        Args:
            data_folder: Path to data folder containing documents
            groq_api_key: API key for Groq
        """
        self.data_folder = data_folder
        self.groq_api_key = groq_api_key or os.getenv("GROQ_API_KEY")
        
        # Initialize all components
        self.data_ingestion = get_data_ingestion()
        self.chunking = get_chunking_strategy()
        self.embedding_service = get_embedding_service()
        self.vector_db = get_vector_database()
        self.query_expansion = get_query_expansion()
        self.prompt_template = get_prompt_template_instance()
        self.groq_client = Groq(api_key=self.groq_api_key) if self.groq_api_key else None
        
        # State tracking
        self.is_indexed = False
        self.last_indexed = None
        self.document_count = 0
        self.chunk_count = 0
        
        logger.info("RAG Orchestrator initialized")
    
    async def initialize(self, force_reindex: bool = False) -> Dict[str, Any]:
        """
        Initialize RAG pipeline - index all documents
        
        Args:
            force_reindex: Force reindexing even if already indexed
            
        Returns:
            Initialization status
        """
        
        if self.is_indexed and not force_reindex:
            logger.info("RAG pipeline already indexed, skipping initialization")
            return {
                'status': 'already_indexed',
                'document_count': self.document_count,
                'chunk_count': self.chunk_count,
                'last_indexed': self.last_indexed
            }
        
        logger.info("Starting RAG pipeline initialization")
        
        try:
            # Step 1: Ingest documents
            logger.info(f"Step 1: Ingesting documents from {self.data_folder}")
            documents = self.data_ingestion.ingest_all_documents(self.data_folder)
            self.document_count = len(documents)
            logger.info(f"Ingested {self.document_count} documents")
            
            if not documents:
                logger.warning("No documents found to ingest")
                return {
                    'status': 'no_documents',
                    'document_count': 0,
                    'chunk_count': 0
                }
            
            # Step 2: Chunk documents
            logger.info("Step 2: Chunking documents with overlap strategy")
            chunks = self.chunking.chunk_documents(documents)
            self.chunk_count = len(chunks)
            logger.info(f"Created {self.chunk_count} chunks from {self.document_count} documents")
            
            # Step 3: Generate embeddings
            logger.info("Step 3: Generating embeddings for chunks")
            embeddings = self.embedding_service.embed_chunks([chunk['content'] for chunk in chunks])
            logger.info(f"Generated {len(embeddings)} embeddings")
            
            # Step 4: Add to vector database
            logger.info("Step 4: Storing embeddings in vector database")
            for i, chunk in enumerate(chunks):
                chunk['embedding'] = embeddings[i]
            
            self.vector_db.add_chunks(chunks)
            logger.info("Embeddings stored in vector database")
            
            # Get database statistics
            db_stats = self.vector_db.get_statistics()
            logger.info(f"Vector database stats: {db_stats}")
            
            self.is_indexed = True
            self.last_indexed = datetime.now()
            
            return {
                'status': 'success',
                'document_count': self.document_count,
                'chunk_count': self.chunk_count,
                'embedding_dimension': len(embeddings[0]) if embeddings else 0,
                'last_indexed': self.last_indexed,
                'vector_db_stats': db_stats
            }
        
        except Exception as e:
            logger.error(f"Error during RAG initialization: {str(e)}", exc_info=True)
            return {
                'status': 'error',
                'error': str(e)
            }
    
    async def query(
        self,
        user_query: str,
        top_k: int = 5,
        evaluate: bool = False
    ) -> Dict[str, Any]:
        """
        Process a user query through the RAG pipeline
        
        Args:
            user_query: User's question
            top_k: Number of context chunks to retrieve
            evaluate: Whether to evaluate the response
            
        Returns:
            Response with retrieved context and LLM generation
        """
        
        if not self.is_indexed:
            return {
                'status': 'error',
                'error': 'RAG pipeline not initialized. Call initialize() first.',
                'query': user_query
            }
        
        logger.info(f"Processing query: {user_query[:100]}...")
        
        try:
            # Step 1: Expand query
            logger.info("Step 1: Expanding query with multiple variations")
            expanded_queries = self.query_expansion.expand_query(user_query)
            logger.info(f"Query expansions: {expanded_queries}")
            
            # Step 2: Embed all expanded queries
            logger.info("Step 2: Embedding expanded queries")
            embedded_queries = self.embedding_service.embed_texts(expanded_queries)
            
            # Step 3: Search vector database for each expanded query
            logger.info("Step 3: Searching vector database")
            all_retrieved_chunks = []
            
            for i, (expanded_query, query_embedding) in enumerate(
                zip(expanded_queries, embedded_queries)
            ):
                chunks = self.vector_db.search(
                    query_embedding=query_embedding,
                    top_k=top_k,
                    metadata_filter=None
                )
                
                # Add relevance score to chunks
                for chunk in chunks:
                    # Calculate similarity score
                    chunk_embedding = np.array(chunk.get('embedding', []))
                    if len(chunk_embedding) > 0:
                        similarity = np.dot(
                            query_embedding / (np.linalg.norm(query_embedding) + 1e-9),
                            chunk_embedding / (np.linalg.norm(chunk_embedding) + 1e-9)
                        )
                        chunk['relevance_score'] = float(similarity)
                    else:
                        chunk['relevance_score'] = 0.5
                    
                    chunk['query_used'] = expanded_query
                
                all_retrieved_chunks.extend(chunks)
            
            # Deduplicate and sort by relevance
            seen_ids = set()
            unique_chunks = []
            for chunk in all_retrieved_chunks:
                chunk_id = chunk.get('id')
                if chunk_id not in seen_ids:
                    seen_ids.add(chunk_id)
                    unique_chunks.append(chunk)
            
            # Sort by relevance score descending
            unique_chunks.sort(
                key=lambda x: x.get('relevance_score', 0),
                reverse=True
            )
            retrieved_chunks = unique_chunks[:top_k]
            
            logger.info(f"Retrieved {len(retrieved_chunks)} unique context chunks")
            
            # Step 4: Create grounded prompt
            logger.info("Step 4: Creating grounded prompt")
            rag_prompt = self.prompt_template.create_rag_prompt(
                user_query=user_query,
                context_chunks=retrieved_chunks
            )
            logger.info(f"Generated RAG prompt ({len(rag_prompt)} chars)")
            
            # Step 5: Call Groq LLM
            logger.info("Step 5: Generating response with Groq LLM")
            llm_response = self._call_groq_api(rag_prompt)
            
            result = {
                'status': 'success',
                'query': user_query,
                'expanded_queries': expanded_queries,
                'retrieved_chunks_count': len(retrieved_chunks),
                'retrieved_chunks': retrieved_chunks,
                'response': llm_response,
                'response_length': len(llm_response),
                'meets_minimum_length': len(llm_response) >= 1000,
                'timestamp': datetime.now().isoformat()
            }
            
            # Step 6: Evaluate response (optional)
            if evaluate:
                logger.info("Step 6: Evaluating response")
                from .evaluation import get_rag_evaluator
                
                evaluator = get_rag_evaluator(self.groq_client)
                eval_results = await evaluator.evaluate_response(
                    query=user_query,
                    response=llm_response,
                    context_chunks=retrieved_chunks
                )
                result['evaluation'] = eval_results
                logger.info(f"Evaluation results: {eval_results.get('overall_score', 0):.2f}")
            
            return result
        
        except Exception as e:
            logger.error(f"Error processing query: {str(e)}", exc_info=True)
            return {
                'status': 'error',
                'error': str(e),
                'query': user_query
            }
    
    def _call_groq_api(self, prompt: str) -> str:
        """
        Call Groq API to generate response
        
        Args:
            prompt: The prompt to send to Groq
            
        Returns:
            Generated response
        """
        
        if not self.groq_client:
            logger.warning("Groq client not available, returning placeholder response")
            return "I don't have access to the Groq API at this moment. Please provide an API key."
        
        try:
            response = self.groq_client.chat.completions.create(
                messages=[
                    {"role": "system", "content": "You are a tourism guide assistant."},
                    {"role": "user", "content": prompt}
                ],
                model="gemma-7b-it",
                temperature=0.7,
                max_tokens=2000,
                top_p=0.9
            )
            
            llm_response = response.choices[0].message.content
            logger.info(f"Received response from Groq ({len(llm_response)} chars)")
            
            return llm_response
        
        except Exception as e:
            logger.error(f"Error calling Groq API: {str(e)}")
            raise
    
    def get_status(self) -> Dict[str, Any]:
        """Get current status of RAG pipeline"""
        
        return {
            'is_indexed': self.is_indexed,
            'last_indexed': self.last_indexed,
            'document_count': self.document_count,
            'chunk_count': self.chunk_count,
            'data_folder': self.data_folder,
            'groq_available': self.groq_client is not None
        }
    
    async def reindex(self) -> Dict[str, Any]:
        """Force reindex of all documents"""
        logger.info("Force reindexing RAG pipeline")
        return await self.initialize(force_reindex=True)


# Global instance
_orchestrator_instance: Optional[RAGOrchestrator] = None


def get_rag_orchestrator(data_folder: str = "data", groq_api_key: str = None) -> RAGOrchestrator:
    """Get RAG Orchestrator instance (singleton pattern)"""
    global _orchestrator_instance
    
    if _orchestrator_instance is None:
        _orchestrator_instance = RAGOrchestrator(data_folder, groq_api_key)
    
    return _orchestrator_instance

