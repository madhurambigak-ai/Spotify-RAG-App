
import os
import re

from fastapi import FastAPI
from pydantic import BaseModel
from dotenv import load_dotenv

from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_openai import OpenAIEmbeddings, ChatOpenAI
from langchain_community.vectorstores import FAISS
from langchain_core.prompts import ChatPromptTemplate
from sentence_transformers import CrossEncoder

from rank_bm25 import BM25Okapi
from sentence_transformers import CrossEncoder


# Load environment variables
load_dotenv()

app = FastAPI(title="Spotify RAG Chatbot")


# 1. Load PDF
PDF_PATH = os.path.join(
    os.path.dirname(__file__),
    "spotify_web_app_architecture.pdf"
)

loader = PyPDFLoader(PDF_PATH)
documents = loader.load()


# 2. Split PDF into chunks
text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=800,
    chunk_overlap=100
)

chunks = text_splitter.split_documents(documents)


# 3. Create FAISS vector database
embeddings = OpenAIEmbeddings(
    model="text-embedding-3-small"
)

vectorstore = FAISS.from_documents(
    chunks,
    embeddings
)


# 4. Create BM25 keyword search
def tokenize(text):
    return re.findall(r"\w+", text.lower())


tokenized_chunks = [
    tokenize(doc.page_content)
    for doc in chunks
]

bm25 = BM25Okapi(tokenized_chunks)


# 5. Load reranking model
reranker = CrossEncoder(
    "cross-encoder/ms-marco-MiniLM-L-6-v2"
)


# 6. Create OpenAI LLM
llm = ChatOpenAI(
    model="gpt-4o-mini",
    temperature=0
)


# Request format
class ChatRequest(BaseModel):
    question: str
    history: list = []


# Home route
@app.get("/")
def home():
    return {
        "message": "Spotify RAG Chatbot is running"
    }


# 7. Hybrid search + reranking
def retrieve_documents(question):

    # FAISS semantic search
    faiss_results = vectorstore.similarity_search(
        question,
        k=5
    )

    # BM25 keyword search
    bm25_results = bm25.get_top_n(
        tokenize(question),
        chunks,
        n=5
    )

    # Combine results and remove duplicates
    combined_results = []
    seen_chunks = set()

    for doc in faiss_results + bm25_results:

        chunk_text = doc.page_content

        if chunk_text not in seen_chunks:
            combined_results.append(doc)
            seen_chunks.add(chunk_text)

    # Prepare question and document pairs
    pairs = [
        (question, doc.page_content)
        for doc in combined_results
    ]

    # Rerank the retrieved documents
    scores = reranker.predict(pairs)

    ranked_results = sorted(
        zip(scores, combined_results),
        key=lambda item: item[0],
        reverse=True
    )

    # Return the top 4 relevant chunks
    final_results = [
        doc for score, doc in ranked_results[:4]
    ]

    return final_results


# 8. Chat API
@app.post("/ask")
def ask_question(request: ChatRequest):

    # Retrieve documents using BM25 + FAISS + Reranker
    docs = retrieve_documents(request.question)

    context = "\n\n".join(
        [doc.page_content for doc in docs]
    )

    # Convert conversation history into text
    chat_history = ""

    for message in request.history:
        chat_history += (
            f"{message['role']}: {message['content']}\n"
        )

    # Prompt
    prompt = ChatPromptTemplate.from_template("""
    You are a helpful Spotify architecture assistant.

    Use the PDF context to answer questions.

    Conversation history:
    {history}

    PDF context:
    {context}

    Current question:
    {question}

    Instructions:
    - Give simple and clear answers.
    - Use conversation history to understand follow-up questions.
    - Use PDF context for factual answers.
    - If the answer is not available in the PDF, say so.
    """)

    chain = prompt | llm

    response = chain.invoke({
        "history": chat_history,
        "context": context,
        "question": request.question
    })

    # Get source PDF pages
    sources = list(set(
        doc.metadata.get("page", 0) + 1
        for doc in docs
    ))

    return {
        "answer": response.content,
        "sources": sources
    }
