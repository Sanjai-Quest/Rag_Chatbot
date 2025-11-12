"""RAG (Retrieval Augmented Generation) engine for document retrieval and response generation."""
from typing import List, Dict, Any, Optional
import asyncio
from datetime import datetime

from sentence_transformers import SentenceTransformer
import chromadb
from chromadb.config import Settings as ChromaSettings
import google.generativeai as genai
from loguru import logger

from config import settings


class RAGEngine:
    """Retrieval Augmented Generation engine for the chatbot."""
    
    def __init__(self):
        """Initialize RAG engine with embeddings, vector store, and LLM."""
        logger.info("Initializing RAG Engine...")
        
        # Initialize embedding model
        self.embedding_model = SentenceTransformer(settings.embedding_model)
        
        # Initialize ChromaDB client
        self.chroma_client = chromadb.PersistentClient(
            path=settings.chroma_persist_dir,
            settings=ChromaSettings(anonymized_telemetry=False)
        )
        
        # Get collections
        self.hr_collection = self.chroma_client.get_collection(name="hr_policies")
        self.it_collection = self.chroma_client.get_collection(name="it_support")
        
        # Initialize Gemini client
        try:
            if settings.gemini_api_key and settings.gemini_api_key not in ["your-gemini-api-key-here", "demo-key"]:
                genai.configure(api_key=settings.gemini_api_key)
                self.llm_model = genai.GenerativeModel(settings.gemini_model)
                self.use_llm = True
                logger.info("Gemini API initialized successfully")
            else:
                self.llm_model = None
                self.use_llm = False
                logger.warning("Gemini API key not configured - using fallback responses")
        except Exception as e:
            logger.error(f"Error initializing Gemini: {e}")
            self.llm_model = None
            self.use_llm = False
        
        logger.info("RAG Engine initialized successfully")
    
    def generate_query_embedding(self, query: str) -> List[float]:
        """Generate embedding for user query."""
        embedding = self.embedding_model.encode(query)
        return embedding.tolist()
    
    def detect_query_category(self, query: str) -> str:
        """Detect the category of the query (HR, IT, or General)."""
        query_lower = query.lower()
        
        # HR keywords
        hr_keywords = [
            'leave', 'salary', 'compensation', 'benefits', 'attendance',
            'policy', 'hr', 'vacation', 'sick', 'holiday', 'payroll',
            'employee', 'conduct', 'performance', 'appraisal'
        ]
        
        # IT keywords
        it_keywords = [
            'password', 'login', 'software', 'hardware', 'network',
            'email', 'laptop', 'computer', 'vpn', 'access', 'security',
            'system', 'application', 'tech', 'technical', 'reset'
        ]
        
        hr_score = sum(1 for kw in hr_keywords if kw in query_lower)
        it_score = sum(1 for kw in it_keywords if kw in query_lower)
        
        if hr_score > it_score:
            return "hr"
        elif it_score > hr_score:
            return "it"
        else:
            return "general"
    
    def retrieve_relevant_documents(
        self, 
        query: str, 
        category: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """Retrieve top-K relevant documents from vector database."""
        
        # Generate query embedding
        query_embedding = self.generate_query_embedding(query)
        
        # Detect category if not provided
        if category is None:
            category = self.detect_query_category(query)
        
        logger.info(f"Retrieving documents for category: {category}")
        
        # Query appropriate collection(s)
        results = []
        
        if category == "hr":
            hr_results = self.hr_collection.query(
                query_embeddings=[query_embedding],
                n_results=settings.top_k_results
            )
            results.extend(self._format_results(hr_results, "HR Policy"))
        
        elif category == "it":
            it_results = self.it_collection.query(
                query_embeddings=[query_embedding],
                n_results=settings.top_k_results
            )
            results.extend(self._format_results(it_results, "IT Support"))
        
        else:  # general - search both
            hr_results = self.hr_collection.query(
                query_embeddings=[query_embedding],
                n_results=2
            )
            it_results = self.it_collection.query(
                query_embeddings=[query_embedding],
                n_results=2
            )
            
            results.extend(self._format_results(hr_results, "HR Policy"))
            results.extend(self._format_results(it_results, "IT Support"))
        
        # Filter by similarity threshold and re-rank
        filtered_results = [
            r for r in results 
            if r['similarity_score'] >= settings.similarity_threshold
        ]
        
        # Sort by similarity score (descending)
        filtered_results.sort(key=lambda x: x['similarity_score'], reverse=True)
        
        # Return top-K results
        return filtered_results[:settings.top_k_results]
    
    def _format_results(self, query_results: Dict, source_type: str) -> List[Dict[str, Any]]:
        """Format ChromaDB query results."""
        formatted = []
        
        if not query_results['documents']:
            return formatted
        
        documents = query_results['documents'][0]
        metadatas = query_results['metadatas'][0]
        distances = query_results['distances'][0]
        
        for doc, metadata, distance in zip(documents, metadatas, distances):
            # Convert distance to similarity score (1 - normalized distance)
            similarity_score = 1.0 / (1.0 + distance)
            
            formatted.append({
                'content': doc,
                'source': metadata.get('source', 'Unknown'),
                'source_type': source_type,
                'page': metadata.get('page', 'N/A'),
                'similarity_score': similarity_score,
                'metadata': metadata
            })
        
        return formatted
    
    def build_context(self, retrieved_docs: List[Dict[str, Any]]) -> str:
        """Build context string from retrieved documents."""
        if not retrieved_docs:
            return "No relevant documents found."
        
        context_parts = []
        for i, doc in enumerate(retrieved_docs, 1):
            context_parts.append(
                f"[Document {i}]\n"
                f"Source: {doc['source_type']} - {doc['source']} (Page {doc['page']})\n"
                f"Content: {doc['content']}\n"
            )
        
        return "\n".join(context_parts)
    
    async def generate_response(
        self, 
        query: str, 
        context: str,
        max_length: int = 500
    ) -> Dict[str, Any]:
        """Generate response using LLM with retrieved context."""
        
        # Use fallback if Gemini not available
        if not self.use_llm:
            return self._generate_fallback_response(context, max_length)
        
        system_prompt = f"""You are an intelligent enterprise assistant chatbot for a public sector organization.

Your role is to provide accurate, helpful responses based ONLY on the provided context documents.

Guidelines:
- Provide concise answers (max {max_length} characters)
- Reference specific policy sections or document sources
- If information is not in the context, say so and suggest contacting the appropriate department
- Maintain a professional, helpful tone
- Use simple, clear language
- For HR queries: Direct to HR department if policy is unclear
- For IT queries: Direct to IT helpdesk if technical issue persists
- Never make up information or policies

Context Documents:
{context}
"""
        
        user_message = f"User Query: {query}\n\nPlease provide a helpful answer based on the context above."
        
        full_prompt = f"{system_prompt}\n\n{user_message}"
        
        try:
            # Use Gemini to generate response
            response = await asyncio.to_thread(
                self.llm_model.generate_content,
                full_prompt
            )
            
            answer = response.text.strip()
            
            # Ensure response is within character limit
            if len(answer) > max_length:
                answer = answer[:max_length-3] + "..."
            
            return {
                "answer": answer,
                "tokens_used": 0,  # Gemini doesn't provide token count in basic API
                "model": settings.gemini_model
            }
        
        except Exception as e:
            logger.error(f"Error generating response with Gemini: {e}")
            return self._generate_fallback_response(context, max_length)
    
    def _generate_fallback_response(self, context: str, max_length: int = 500) -> Dict[str, Any]:
        """Generate fallback response from context when OpenAI is not available."""
        # Extract the first document content from context
        if "[Document 1]" in context:
            parts = context.split("[Document 1]")[1].split("Content: ")
            if len(parts) > 1:
                answer = parts[1].split("\n\n")[0].strip()
                
                # Ensure within character limit
                if len(answer) > max_length:
                    answer = answer[:max_length-3] + "..."
                
                return {
                    "answer": answer,
                    "tokens_used": 0,
                    "model": "fallback"
                }
        
        return {
            "answer": "Based on our policy documents, please contact the appropriate department for detailed information:\n- HR queries: hr@organization.gov\n- IT support: itsupport@organization.gov",
            "tokens_used": 0,
            "model": "fallback"
        }
    
    async def process_query(self, query: str, category: Optional[str] = None) -> Dict[str, Any]:
        """Process user query end-to-end: retrieve documents and generate response."""
        start_time = datetime.utcnow()
        
        # Retrieve relevant documents
        retrieved_docs = self.retrieve_relevant_documents(query, category)
        
        if not retrieved_docs:
            return {
                "query": query,
                "answer": "I couldn't find relevant information in our knowledge base. Please contact the appropriate department:\n- HR queries: hr@organization.gov\n- IT support: itsupport@organization.gov",
                "sources": [],
                "category": category or self.detect_query_category(query),
                "processing_time": (datetime.utcnow() - start_time).total_seconds(),
                "tokens_used": 0
            }
        
        # Build context from retrieved documents
        context = self.build_context(retrieved_docs)
        
        # Generate response
        response_data = await self.generate_response(query, context)
        
        # Prepare source references
        sources = [
            {
                "source_type": doc['source_type'],
                "document": doc['source'],
                "page": doc['page'],
                "relevance": round(doc['similarity_score'], 3)
            }
            for doc in retrieved_docs
        ]
        
        processing_time = (datetime.utcnow() - start_time).total_seconds()
        
        return {
            "query": query,
            "answer": response_data.get("answer", ""),
            "sources": sources,
            "category": category or self.detect_query_category(query),
            "processing_time": processing_time,
            "tokens_used": response_data.get("tokens_used", 0)
        }


# Global RAG engine instance
rag_engine = None

def get_rag_engine() -> RAGEngine:
    """Get or create RAG engine instance."""
    global rag_engine
    if rag_engine is None:
        rag_engine = RAGEngine()
    return rag_engine
