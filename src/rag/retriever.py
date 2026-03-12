from dotenv import load_dotenv
from langchain_community.vectorstores import FAISS
from langchain_openai import OpenAIEmbeddings

load_dotenv()

INDEX_DIR = "data/faiss_index"

embeddings = OpenAIEmbeddings(model="text-embedding-3-small")
vectorstore = FAISS.load_local(
    INDEX_DIR,
    embeddings,
    allow_dangerous_deserialization=True,
)


def _format_docs(docs) -> str:
    blocks = []

    for i, doc in enumerate(docs, start=1):
        metadata = doc.metadata or {}
        company = metadata.get("company_name", "unknown")
        source = metadata.get("source_file", metadata.get("source", "unknown"))
        content = doc.page_content.strip()

        blocks.append(f"[Chunk {i}] company={company}; source={source}\n{content}")

    return "\n\n".join(blocks)


def retrieve_company_info(query: str, k: int = 3) -> str:
    docs = vectorstore.similarity_search(query, k=k)

    if not docs:
        return "No relevant documents found."

    return _format_docs(docs)


def retrieve_company_info_for_company(company_name: str, query: str, k: int = 3) -> str:
    normalized = company_name.strip()

    docs = vectorstore.similarity_search(
        query,
        k=k,
        filter={"company_name": normalized},
    )

    if not docs:
        broad_docs = vectorstore.similarity_search(f"{normalized} {query}", k=max(k, 5))
        docs = [
            doc
            for doc in broad_docs
            if normalized.lower() in (doc.metadata.get("company_name", "").lower())
        ][:k]

    if not docs:
        return f"No relevant documents found for company: {company_name}"

    return _format_docs(docs)
