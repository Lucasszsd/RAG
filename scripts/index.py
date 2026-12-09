"""
Script de INDEXAÇÃO (roda UMA vez, ou quando a base muda).

Lê os arquivos de data/, quebra em chunks, gera embeddings e salva
tudo no banco vetorial. Isso é a "estante sendo montada" - ainda NÃO
é o RAG respondendo, é a preparação.

Uso:
    python -m scripts.index
"""
import sys
from pathlib import Path

# Permite rodar com `python -m scripts.index` a partir da raiz do projeto
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src import config
from src.embeddings import Embedder
from src.vector_store import VectorStore


def chunk_text(texto: str, size: int, overlap: int) -> list[str]:
    """
    Quebra um texto grande em pedaços menores (chunks) com sobreposição.

    Por que chunking? O LLM tem janela de contexto limitada e a busca
    fica mais precisa com trechos pequenos. A sobreposição evita cortar
    uma ideia exatamente no limite de dois chunks.
    """
    chunks = []
    inicio = 0
    while inicio < len(texto):
        fim = inicio + size
        pedaco = texto[inicio:fim].strip()
        if pedaco:
            chunks.append(pedaco)
        inicio += size - overlap  # anda pra frente, mas volta um pouco
    return chunks


def carregar_documentos() -> list[dict]:
    """Lê todos os .md e .txt da pasta data/."""
    docs = []
    for caminho in sorted(config.DATA_DIR.glob("*")):
        if caminho.suffix.lower() in (".md", ".txt"):
            texto = caminho.read_text(encoding="utf-8")
            docs.append({"fonte": caminho.name, "texto": texto})
    return docs


def main():
    print("=" * 60)
    print("INDEXAÇÃO DA BASE DE CONHECIMENTO")
    print("=" * 60)

    documentos = carregar_documentos()
    if not documentos:
        print(f"Nenhum documento encontrado em {config.DATA_DIR}")
        return

    embedder = Embedder()
    store = VectorStore()
    store.reset()  # recria a coleção do zero

    ids, textos, metadados = [], [], []
    for doc in documentos:
        chunks = chunk_text(doc["texto"], config.CHUNK_SIZE, config.CHUNK_OVERLAP)
        print(f"  {doc['fonte']}: {len(chunks)} chunk(s)")
        for i, chunk in enumerate(chunks):
            ids.append(f"{doc['fonte']}::{i}")
            textos.append(chunk)
            metadados.append({"fonte": doc["fonte"]})

    print(f"\nGerando embeddings de {len(textos)} chunks ...")
    vetores = embedder.encode(textos)

    print("Salvando no banco vetorial ...")
    store.add(ids, textos, vetores, metadados)

    print(f"\n✅ Pronto! {store.count()} chunks indexados em {config.STORAGE_DIR}")


if __name__ == "__main__":
    main()
