"""
Camada do BANCO VETORIAL (Chroma, persistente em disco).

Guarda os vetores + o texto original + metadados, e sabe responder:
"me dê os N trechos mais parecidos com este vetor de pergunta".
"""
import chromadb

from . import config


class VectorStore:
    def __init__(self):
        # PersistentClient salva tudo em disco (pasta storage/),
        # então o índice sobrevive entre execuções.
        self.client = chromadb.PersistentClient(path=str(config.STORAGE_DIR))
        self.collection = self.client.get_or_create_collection(
            name=config.COLLECTION_NAME,
            # cosine = mede similaridade por ângulo entre vetores,
            # padrão para busca semântica.
            metadata={"hnsw:space": "cosine"},
        )

    def reset(self):
        """Apaga e recria a coleção (útil para reindexar do zero)."""
        self.client.delete_collection(config.COLLECTION_NAME)
        self.collection = self.client.get_or_create_collection(
            name=config.COLLECTION_NAME,
            metadata={"hnsw:space": "cosine"},
        )

    def add(self, ids: list[str], textos: list[str],
            vetores: list[list[float]], metadados: list[dict]):
        """Indexa um lote de trechos no banco."""
        self.collection.add(
            ids=ids,
            documents=textos,
            embeddings=vetores,
            metadatas=metadados,
        )

    def search(self, vetor_pergunta: list[float], top_k: int = config.TOP_K):
        """Retorna os top_k trechos mais parecidos com a pergunta."""
        resultado = self.collection.query(
            query_embeddings=[vetor_pergunta],
            n_results=top_k,
        )
        # Reempacota num formato simples de usar: lista de dicts.
        trechos = []
        for texto, meta, dist in zip(
            resultado["documents"][0],
            resultado["metadatas"][0],
            resultado["distances"][0],
        ):
            trechos.append({"texto": texto, "fonte": meta.get("fonte"), "distancia": dist})
        return trechos

    def count(self) -> int:
        return self.collection.count()
