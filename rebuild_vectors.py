"""Rebuild the ChromaDB vector store from docs PDFs using batched embeddings.

Run from ~/capstone-ai-kb with the project venv active:
    python rebuild_vectors.py

Batching turns ~3341 single API calls into ~105 batched calls.
"""
import asyncio
import glob
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from dotenv import load_dotenv

load_dotenv()

import chromadb
import fitz
from openai import AsyncOpenAI

from app.routers.documents import chunk_by_char, clean_extracted_text

BATCH_SIZE = 32
COLLECTION = "kb_1"
CHROMA_PATH = "./data/chroma"
PDF_DIR = "data/docs/docs-pdf"

# 语料口径 = 简历评测口径：tutorial 1,314 + reference 2,027 = 3,341 chunks
# （hit@3=0.79 / hit@10=0.90 就是在这两个文件上测的；其余 PDF 不进库）
CORPUS_FILES = ["tutorial.pdf", "reference.pdf"]


def _client():
    return AsyncOpenAI(
        api_key=os.getenv("SILICONFLOW_API_KEY"),
        base_url=os.getenv("SILICONFLOW_BASE_URL", "https://api.siliconflow.cn/v1"),
    )


async def embed_batch(client, texts):
    resp = await client.embeddings.create(model="Pro/BAAI/bge-m3", input=texts)
    return [d.embedding for d in resp.data]


async def main():
    pdfs = [os.path.join(PDF_DIR, name) for name in CORPUS_FILES]
    pdfs = [p for p in pdfs if os.path.exists(p)]
    if not pdfs:
        print("[rebuild] none of %s found in %s" % (CORPUS_FILES, PDF_DIR))
        return
    print("[rebuild] corpus = %s" % [os.path.basename(p) for p in pdfs])

    collection = chromadb.PersistentClient(CHROMA_PATH).get_or_create_collection(COLLECTION)
    client = _client()
    total = 0

    for doc_id, path in enumerate(pdfs, start=1):
        with fitz.open(path) as doc:
            raw = "\n".join(page.get_text() for page in doc)
        chunks = chunk_by_char(clean_extracted_text(raw), chunk_size=300, overlap=30)
        if not chunks:
            continue

        ids = ["chunk_%d_%d" % (doc_id, i) for i in range(len(chunks))]
        metas = [{"doc_id": doc_id, "chunk_index": i} for i in range(len(chunks))]

        for start in range(0, len(chunks), BATCH_SIZE):
            end = start + BATCH_SIZE
            embs = await embed_batch(client, chunks[start:end])
            collection.add(
                documents=chunks[start:end],
                embeddings=embs,
                metadatas=metas[start:end],
                ids=ids[start:end],
            )
            done = min(end, len(chunks))
            print("  [%s] %d/%d" % (os.path.basename(path), done, len(chunks)), flush=True)

        total += len(chunks)
        print("[rebuild] %s -> %d chunks" % (os.path.basename(path), len(chunks)), flush=True)

    print("[rebuild] DONE. collection=%s total=%d" % (COLLECTION, collection.count()))


if __name__ == "__main__":
    asyncio.run(main())
