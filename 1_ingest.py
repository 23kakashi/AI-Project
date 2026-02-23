import os
import shutil
from langchain_chroma import Chroma
from langchain_ollama import OllamaEmbeddings
from langchain_text_splitters import CharacterTextSplitter
# from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document
# from langchain_community.document_loaders import PyPDFLoader


db_path = "./my_vector_db"

# Clean up any existing vector database
if os.path.exists(db_path):
    print("Cleaning up existing vector database...")
    shutil.rmtree(db_path)

# 1. The DATA (first memory)
with open("notes.txt", "r", encoding="utf-8") as file:
    raw_text = file.read()  

# pdf_path = "sample.pdf"
# print(f"Loading PDF from {pdf_path}...")
# loader = PyPDFLoader(pdf_path)
# pages = loader.load()

# 2. SPLIT the DATA into smaller chunks (second memory)
text_splitter = CharacterTextSplitter(chunk_size=50, chunk_overlap=0)
chunks = text_splitter.split_text(raw_text)

# text_splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50)
# chunks = text_splitter.split_documents(pages)

# Convert the chunks into a format Langchain understands (Documents)
docs = [Document(page_content=x) for x in chunks]


# 3. EMBED the DATA (third memory) and STORE it in a vector database (fourth memory)
print("Translating text to numbers and saving to vector database...")
# print(f"Translating {len(chunks)} chunks and saving to vector database...")

embeddings = OllamaEmbeddings(model="nomic-embed-text")

vector_db = Chroma.from_documents(
    documents=docs, 
    # documents=chunks,
    embedding=embeddings,
    persist_directory=db_path)

print("Success! Your AI's memory has been saved to the './my_vector_db' directory.")


