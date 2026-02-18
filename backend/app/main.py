from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import os
from core.rag_handler import RAGHandler

app = FastAPI(
    title="RAG-based Document Q&A API",
    description="API for uploading documents and asking questions based on their content.",
    version="1.0.0"
)

# CORS (Cross-Origin Resource Sharing) configuration
# Allows the frontend (running on a different port) to communicate with the backend
origins = [
    "http://localhost:3000",  # React frontend
    "http://localhost:3001",  # Another frontend (if needed)
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-memory storage for RAG handler instance
rag_handler = RAGHandler()

class QueryRequest(BaseModel):
    question: str

@app.post('/', tags=['Health Check'])
def read_root():
    '''Root endpoint for health check'''
    return {"status": "RAG-based Document Q&A API is running!"}

@app.post('/upload', tags=['Document Management'])
async def upload_document(file: UploadFile = File(...)):
    '''
    Endpoint to upload a document.
    The document is processed and stored in-memory for querying.
    '''
    if not (file.filename.endswith('.txt') or file.filename.endswith('.pdf')):
        raise HTTPException(status_code=400, detail="Unsupported file type. Please upload a PDF or TXT file.")

    try:
        # Read the file contents
        contents = await file.read()

        # Add the file contents to the RAG handler
        rag_handler.add_file(contents, file.filename)
        return {'message': f"Successfully uploaded and processed {file.filename}"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to process the document: {str(e)}")

@app.post('/query', tags=['Query'])
async def query_document(request: QueryRequest):
    '''
    Endpoint to query the uploaded document.
    Returns an answer based on the content of the document.
    '''
    if rag_handler.vector_store is None:
        raise HTTPException(status_code=400, detail="No document uploaded. Please upload a document before querying.")
    try:
        # Retrieve relevant context chunks
        result = rag_handler.ask(request.question)
        return {'question': request.question, **result}
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to process the query: {str(e)}")
    
@app.post('/reset', tags=['Document Management'])
def reset_rag():
    rag_handler.clear()
    return {"message": "Cleared uploaded documents and reset vector store."}
