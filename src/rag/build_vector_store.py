from pathlib import Path
from langchain_community.document_loaders import TextLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_openai import OpenAIEmbeddings
from langchain_community.vectorstores import FAISS
from dotenv import load_dotenv

load_dotenv()

DOCS_DIR = Path("data/docs")
INDEX_DIR = "data/faiss_index"

documents = []

for file_path in DOCS_DIR.glob("*.txt"):
    loader = TextLoader(str(file_path), encoding="utf-8")
    loaded_docs = loader.load()

    company_name = file_path.stem.replace("_", " ").title()

    for doc in loaded_docs:
        doc.metadata["company_name"] = company_name
        doc.metadata["source_file"] = file_path.name

    documents.extend(loaded_docs)

splitter = RecursiveCharacterTextSplitter(
    chunk_size=500,
    chunk_overlap=50,
)

chunks = splitter.split_documents(documents)

embeddings = OpenAIEmbeddings(model="text-embedding-3-small")
vectorstore = FAISS.from_documents(chunks, embeddings)

vectorstore.save_local(INDEX_DIR)

print(f"Built vector store with {len(chunks)} chunks.")

print("\nSample chunk metadata:")
for chunk in chunks[:5]:
    print(chunk.metadata)