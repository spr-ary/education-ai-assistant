from langchain_text_splitters import RecursiveCharacterTextSplitter
from sentence_transformers import SentenceTransformer 
import faiss
import numpy as np
import io
from PyPDF2 import PdfReader
from transformers import pipeline

class RAGHandler:
    def __init__(self):
        self.vector_store = None
        self.chunks = []
        self.chunk_meta = []   
        # Load a pre-trained model for generating embeddings
        self.embedding_model = SentenceTransformer('all-MiniLM-L6-v2')
        self.qa_pipeline = pipeline("question-answering", model='distilbert-base-uncased-distilled-squad')
        
    def clear(self):
        self.vector_store = None
        self.chunks = []
        if hasattr(self, "chunk_meta"):
            self.chunk_meta = []

    def add_file(self, contents: bytes, filename: str):
        text = ''
        if filename.endswith('.pdf'):
            reader = PdfReader(io.BytesIO(contents))
            for page in reader.pages:
                page_text = page.extract_text() or ""
                text += page_text + "\n"
        else:
            text = contents.decode('utf-8')

        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200,
            length_function=len
        )

        new_chunks = text_splitter.split_text(text)

        if not new_chunks:
            raise ValueError("No readable text found in the PDF. It may be a scanned/image-only PDF.")

        self.chunks.extend(new_chunks)

        embeddings = self.embedding_model.encode(new_chunks, convert_to_tensor=False)
        embeddings = np.array(embeddings, dtype=np.float32)

        if embeddings.ndim != 2 or embeddings.shape[0] == 0:
            raise ValueError("Failed to create embeddings (empty text). Try another PDF or use a text-based PDF.")

        if self.vector_store is None:
            embedding_dimension = embeddings.shape[1]
            self.vector_store = faiss.IndexFlatL2(embedding_dimension)

        self.vector_store.add(embeddings)


    def retrieve_context(self, query: str, top_k: int = 3) -> list[str]:
        if self.vector_store is None or len(self.chunks) == 0:
            raise ValueError("RAG handler is not initialized. Please upload a document first.")
        
        top_k = min(top_k, len(self.chunks))

        # Create an embedding for the user's query
        query_embedding = self.embedding_model.encode([query], convert_to_tensor=False)

        # Search for the most similar chunks in the vector store
        distances, indices = self.vector_store.search(np.array(query_embedding, dtype=np.float32), top_k)

        # Retrieve the corresponding text chunks
        retrieved_chunks = []
        for i in indices[0]:
            if i == -1:
                continue

            if 0 <= i < len(self.chunks):
                retrieved_chunks.append(self.chunks[i])

        if len(retrieved_chunks) == 0:
            raise ValueError("No relevant context found in the uploaded document.")

        return retrieved_chunks

    def retrieve_context_with_sources(self, query: str, top_k: int = 3) -> list[dict]:
        if self.vector_store is None:
            raise ValueError("RAG handler is not initialized. Please upload a document first.")

        query_embedding = self.embedding_model.encode([query], convert_to_tensor=False)
        query_embedding = np.array(query_embedding, dtype=np.float32)

        distances, indices = self.vector_store.search(query_embedding, top_k)

        results = []
        for rank, chunk_idx in enumerate(indices[0]):
            text = self.chunks[chunk_idx]
            meta = self.chunk_meta[chunk_idx] if chunk_idx < len(self.chunk_meta) else {}
            results.append({
                "rank": rank + 1,
                "distance": float(distances[0][rank]), 
                "text": text,
                "filename": meta.get("filename"),
                "page": meta.get("page"),
            })
        return results
    
    def generate_answer(self, query: str, context_chunks: list[str]) -> str:
        context = " ".join(context_chunks)
        result = self.qa_pipeline(question=query, context=context)
        return result['answer']
    
    def ask(self, query: str, top_k: int = 3) -> dict:
        sources = self.retrieve_context_with_sources(query, top_k=top_k)
        context_chunks = [s["text"] for s in sources]
        answer = self.generate_answer(query, context_chunks)
        return {"answer": answer, "sources": sources}

