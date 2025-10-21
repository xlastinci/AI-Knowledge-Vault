from fastapi import FastAPI, APIRouter, HTTPException, Depends, UploadFile, File, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field, ConfigDict, EmailStr
from typing import List, Optional
import uuid
from datetime import datetime, timezone, timedelta
import bcrypt
import jwt
from PyPDF2 import PdfReader
from docx import Document
import io
import chromadb
from chromadb.config import Settings
from sentence_transformers import SentenceTransformer
from emergentintegrations.llm.chat import LlmChat, UserMessage
import asyncio

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# JWT Config
JWT_SECRET = os.environ.get('JWT_SECRET', 'your-secret-key-change-in-production')
JWT_ALGORITHM = 'HS256'

# Chroma DB setup
CHROMA_PERSIST_DIR = os.environ.get('CHROMA_PERSIST_DIR', '/app/backend/chroma_db')
Path(CHROMA_PERSIST_DIR).mkdir(parents=True, exist_ok=True)

chroma_client = chromadb.PersistentClient(path=CHROMA_PERSIST_DIR)

# Embedding model (local, free)
embedding_model = SentenceTransformer('all-MiniLM-L6-v2')

# LLM Config
EMERGENT_LLM_KEY = os.environ.get('EMERGENT_LLM_KEY')

security = HTTPBearer()

app = FastAPI()
api_router = APIRouter(prefix="/api")

# Models
class User(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    email: EmailStr
    name: str
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    plan: str = "basic"
    storage_used: int = 0  # in bytes
    queries_count: int = 0

class UserRegister(BaseModel):
    email: EmailStr
    password: str
    name: str

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class TokenResponse(BaseModel):
    token: str
    user: User

class DocumentModel(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    user_id: str
    filename: str
    file_size: int
    file_type: str
    uploaded_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    chunk_count: int = 0

class QueryModel(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    user_id: str
    query: str
    response: str
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class QueryRequest(BaseModel):
    query: str

class QueryResponse(BaseModel):
    response: str
    sources: List[str] = []

# Auth helpers
def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

def verify_password(password: str, hashed: str) -> bool:
    return bcrypt.checkpw(password.encode('utf-8'), hashed.encode('utf-8'))

def create_token(user_id: str) -> str:
    payload = {
        'user_id': user_id,
        'exp': datetime.now(timezone.utc) + timedelta(days=30)
    }
    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)

async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)) -> dict:
    try:
        token = credentials.credentials
        payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
        user_id = payload.get('user_id')
        user = await db.users.find_one({'id': user_id}, {'_id': 0, 'password': 0})
        if not user:
            raise HTTPException(status_code=401, detail='User not found')
        return user
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail='Token expired')
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail='Invalid token')

# Document processing helpers
def extract_text_from_pdf(file_content: bytes) -> str:
    pdf_reader = PdfReader(io.BytesIO(file_content))
    text = ''
    for page in pdf_reader.pages:
        text += page.extract_text() + '\n'
    return text

def extract_text_from_docx(file_content: bytes) -> str:
    doc = Document(io.BytesIO(file_content))
    text = ''
    for paragraph in doc.paragraphs:
        text += paragraph.text + '\n'
    return text

def extract_text_from_txt(file_content: bytes) -> str:
    return file_content.decode('utf-8', errors='ignore')

def chunk_text(text: str, chunk_size: int = 500) -> List[str]:
    """Split text into chunks of approximately chunk_size characters"""
    words = text.split()
    chunks = []
    current_chunk = []
    current_size = 0
    
    for word in words:
        current_chunk.append(word)
        current_size += len(word) + 1
        if current_size >= chunk_size:
            chunks.append(' '.join(current_chunk))
            current_chunk = []
            current_size = 0
    
    if current_chunk:
        chunks.append(' '.join(current_chunk))
    
    return chunks

# API Routes
@api_router.post("/auth/register", response_model=TokenResponse)
async def register(user_data: UserRegister):
    existing_user = await db.users.find_one({'email': user_data.email})
    if existing_user:
        raise HTTPException(status_code=400, detail='Email already registered')
    
    user = User(
        email=user_data.email,
        name=user_data.name
    )
    
    user_doc = user.model_dump()
    user_doc['password'] = hash_password(user_data.password)
    user_doc['created_at'] = user_doc['created_at'].isoformat()
    
    await db.users.insert_one(user_doc)
    
    # Create user's collection in ChromaDB
    try:
        chroma_client.get_or_create_collection(name=f"user_{user.id}")
    except Exception as e:
        logging.error(f"Error creating ChromaDB collection: {e}")
    
    token = create_token(user.id)
    return TokenResponse(token=token, user=user)

@api_router.post("/auth/login", response_model=TokenResponse)
async def login(credentials: UserLogin):
    user_doc = await db.users.find_one({'email': credentials.email})
    if not user_doc:
        raise HTTPException(status_code=401, detail='Invalid credentials')
    
    if not verify_password(credentials.password, user_doc['password']):
        raise HTTPException(status_code=401, detail='Invalid credentials')
    
    # Remove password and _id from response
    user_doc.pop('password', None)
    user_doc.pop('_id', None)
    
    # Convert datetime strings back to datetime objects
    if isinstance(user_doc.get('created_at'), str):
        user_doc['created_at'] = datetime.fromisoformat(user_doc['created_at'])
    
    user = User(**user_doc)
    token = create_token(user.id)
    return TokenResponse(token=token, user=user)

@api_router.get("/auth/me", response_model=User)
async def get_me(current_user: dict = Depends(get_current_user)):
    if isinstance(current_user.get('created_at'), str):
        current_user['created_at'] = datetime.fromisoformat(current_user['created_at'])
    return User(**current_user)

@api_router.post("/documents/upload")
async def upload_document(
    file: UploadFile = File(...),
    current_user: dict = Depends(get_current_user)
):
    # Validate file type
    allowed_types = ['application/pdf', 'application/vnd.openxmlformats-officedocument.wordprocessingml.document', 'text/plain']
    if file.content_type not in allowed_types:
        raise HTTPException(status_code=400, detail='File type not supported. Please upload PDF, DOCX, or TXT files.')
    
    # Read file content
    file_content = await file.read()
    file_size = len(file_content)
    
    # Extract text based on file type
    try:
        if file.content_type == 'application/pdf':
            text = extract_text_from_pdf(file_content)
        elif file.content_type == 'application/vnd.openxmlformats-officedocument.wordprocessingml.document':
            text = extract_text_from_docx(file_content)
        else:
            text = extract_text_from_txt(file_content)
    except Exception as e:
        logging.error(f"Error extracting text: {e}")
        raise HTTPException(status_code=400, detail='Failed to extract text from file')
    
    if not text.strip():
        raise HTTPException(status_code=400, detail='No text content found in file')
    
    # Chunk the text
    chunks = chunk_text(text)
    
    # Create document record
    document = DocumentModel(
        user_id=current_user['id'],
        filename=file.filename,
        file_size=file_size,
        file_type=file.content_type,
        chunk_count=len(chunks)
    )
    
    doc_dict = document.model_dump()
    doc_dict['uploaded_at'] = doc_dict['uploaded_at'].isoformat()
    await db.documents.insert_one(doc_dict)
    
    # Embed and store in ChromaDB
    try:
        collection = chroma_client.get_or_create_collection(name=f"user_{current_user['id']}")
        
        embeddings = embedding_model.encode(chunks).tolist()
        
        ids = [f"{document.id}_chunk_{i}" for i in range(len(chunks))]
        metadatas = [{
            'document_id': document.id,
            'filename': file.filename,
            'chunk_index': i
        } for i in range(len(chunks))]
        
        collection.add(
            embeddings=embeddings,
            documents=chunks,
            metadatas=metadatas,
            ids=ids
        )
    except Exception as e:
        logging.error(f"Error storing embeddings: {e}")
        raise HTTPException(status_code=500, detail='Failed to process document')
    
    # Update user storage
    await db.users.update_one(
        {'id': current_user['id']},
        {'$inc': {'storage_used': file_size}}
    )
    
    return {
        'message': 'Document uploaded successfully',
        'document': document.model_dump(),
        'chunks_created': len(chunks)
    }

@api_router.get("/documents", response_model=List[DocumentModel])
async def get_documents(current_user: dict = Depends(get_current_user)):
    documents = await db.documents.find(
        {'user_id': current_user['id']},
        {'_id': 0}
    ).sort('uploaded_at', -1).to_list(1000)
    
    for doc in documents:
        if isinstance(doc.get('uploaded_at'), str):
            doc['uploaded_at'] = datetime.fromisoformat(doc['uploaded_at'])
    
    return documents

@api_router.delete("/documents/{document_id}")
async def delete_document(
    document_id: str,
    current_user: dict = Depends(get_current_user)
):
    document = await db.documents.find_one({
        'id': document_id,
        'user_id': current_user['id']
    })
    
    if not document:
        raise HTTPException(status_code=404, detail='Document not found')
    
    # Delete from ChromaDB
    try:
        collection = chroma_client.get_collection(name=f"user_{current_user['id']}")
        # Get all chunk IDs for this document
        results = collection.get(
            where={'document_id': document_id}
        )
        if results['ids']:
            collection.delete(ids=results['ids'])
    except Exception as e:
        logging.error(f"Error deleting from ChromaDB: {e}")
    
    # Delete from MongoDB
    await db.documents.delete_one({'id': document_id})
    
    # Update user storage
    await db.users.update_one(
        {'id': current_user['id']},
        {'$inc': {'storage_used': -document['file_size']}}
    )
    
    return {'message': 'Document deleted successfully'}

@api_router.post("/query", response_model=QueryResponse)
async def query_documents(
    query_req: QueryRequest,
    current_user: dict = Depends(get_current_user)
):
    try:
        collection = chroma_client.get_collection(name=f"user_{current_user['id']}")
    except Exception:
        raise HTTPException(status_code=400, detail='No documents uploaded yet. Please upload documents first.')
    
    # Embed the query
    query_embedding = embedding_model.encode([query_req.query]).tolist()
    
    # Search for relevant chunks
    try:
        results = collection.query(
            query_embeddings=query_embedding,
            n_results=5
        )
    except Exception as e:
        logging.error(f"Error querying ChromaDB: {e}")
        raise HTTPException(status_code=500, detail='Failed to search documents')
    
    if not results['documents'][0]:
        return QueryResponse(
            response="I couldn't find any relevant information in your documents to answer that question.",
            sources=[]
        )
    
    # Get relevant chunks
    relevant_chunks = results['documents'][0]
    sources = [meta['filename'] for meta in results['metadatas'][0]]
    
    # Create context for LLM
    context = "\n\n".join(relevant_chunks)
    
    # Query LLM
    try:
        llm_chat = LlmChat(
            api_key=EMERGENT_LLM_KEY,
            session_id=f"user_{current_user['id']}_query",
            system_message="You are a helpful AI assistant that answers questions based on the user's documents. Only use the provided context to answer questions. If you can't find the answer in the context, say so."
        ).with_model("openai", "gpt-4o-mini")
        
        user_message = UserMessage(
            text=f"Context from documents:\n{context}\n\nQuestion: {query_req.query}"
        )
        
        response = await llm_chat.send_message(user_message)
    except Exception as e:
        logging.error(f"Error querying LLM: {e}")
        raise HTTPException(status_code=500, detail='Failed to generate response')
    
    # Save query to database
    query_model = QueryModel(
        user_id=current_user['id'],
        query=query_req.query,
        response=response
    )
    
    query_dict = query_model.model_dump()
    query_dict['created_at'] = query_dict['created_at'].isoformat()
    await db.queries.insert_one(query_dict)
    
    # Update user query count
    await db.users.update_one(
        {'id': current_user['id']},
        {'$inc': {'queries_count': 1}}
    )
    
    return QueryResponse(
        response=response,
        sources=list(set(sources))
    )

@api_router.get("/queries", response_model=List[QueryModel])
async def get_queries(current_user: dict = Depends(get_current_user)):
    queries = await db.queries.find(
        {'user_id': current_user['id']},
        {'_id': 0}
    ).sort('created_at', -1).limit(50).to_list(50)
    
    for query in queries:
        if isinstance(query.get('created_at'), str):
            query['created_at'] = datetime.fromisoformat(query['created_at'])
    
    return queries

@api_router.get("/stats")
async def get_stats(current_user: dict = Depends(get_current_user)):
    doc_count = await db.documents.count_documents({'user_id': current_user['id']})
    query_count = await db.queries.count_documents({'user_id': current_user['id']})
    
    return {
        'documents': doc_count,
        'queries': query_count,
        'storage_used': current_user.get('storage_used', 0),
        'plan': current_user.get('plan', 'basic')
    }

app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()