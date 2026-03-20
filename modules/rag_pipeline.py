import os
import uuid
import chromadb
from sentence_transformers import SentenceTransformer
from langchain.text_splitter import RecursiveCharacterTextSplitter
from config import Config
from modules.logger_config import setup_logger

logger = setup_logger('rag_pipeline', 'rag.log')

# Initialize Embedding Model
logger.info("Loading embedding model all-MiniLM-L6-v2")
try:
    embedding_model = SentenceTransformer('all-MiniLM-L6-v2')
except Exception as e:
    logger.error("Failed to load SentenceTransformer model", exc_info=True)

# Initialize ChromaDB Client
db_client = chromadb.PersistentClient(path=Config.CHROMA_DB_PATH)
collection_name = "resume_chunks"
collection = db_client.get_or_create_collection(name=collection_name)

def process_and_store_resume(text):
    """Chunk the resume text, embed, and store in ChromaDB"""
    session_id = str(uuid.uuid4())
    logger.info(f"Processing resume text for session {session_id}")
    
    try:
        splitter = RecursiveCharacterTextSplitter(
            chunk_size=500,
            chunk_overlap=50,
            separators=["\n\n", "\n", " ", ""]
        )
        chunks = splitter.split_text(text)
        logger.info(f"Created {len(chunks)} chunks for session {session_id}")
        
        embeddings = embedding_model.encode(chunks)
        
        ids = [f"{session_id}_{i}" for i in range(len(chunks))]
        metadatas = [{"session_id": session_id, "chunk_index": i} for i in range(len(chunks))]
        
        collection.add(
            ids=ids,
            embeddings=embeddings.tolist(),
            documents=chunks,
            metadatas=metadatas
        )
        logger.info(f"Successfully stored {len(chunks)} chunks in ChromaDB for session {session_id}")
        return session_id
        
    except Exception as e:
        logger.error(f"Error processing and storing resume for session {session_id}", exc_info=True)
        return None

def retrieve_relevant_chunks(session_id, query_text, top_k=5):
    """Retrieve relevant chunks from ChromaDB based on job description"""
    logger.info(f"Retrieving top {top_k} chunks for session {session_id}")
    try:
        query_embedding = embedding_model.encode([query_text])[0]
        
        results = collection.query(
            query_embeddings=[query_embedding.tolist()],
            n_results=top_k,
            where={"session_id": session_id}
        )
        
        if results and 'documents' in results and len(results['documents']) > 0:
            logger.info(f"Retrieved {len(results['documents'][0])} chunks")
            return results['documents'][0]
        
        logger.warning(f"No documents retrieved for session {session_id}")
        return []
    except Exception as e:
        logger.error(f"Error retrieving chunks for session {session_id}", exc_info=True)
        return []

def cleanup_session_data(session_id):
    """Remove data for a session after analysis"""
    try:
        collection.delete(where={"session_id": session_id})
        logger.info(f"Cleaned up ChromaDB data for session {session_id}")
    except Exception as e:
        logger.error(f"Error cleaning up session {session_id}", exc_info=True)
