"""
Script para PERGUNTAR (o RAG rodando de verdade).

Carrega os modelos, conecta no banco já indexado e entra num loop
de perguntas. Cada pergunta dispara os 3 passos do RAG.

Uso:
    python -m scripts.ask                 # modo interativo
    python -m scripts.ask "sua pergunta"  # pergunta única
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.embeddings import Embedder
from src.vector_store import VectorStore
from src.llm import LLM
from src.rag import RAG


def mostrar(resultado: dict):
    print("\n" + "-" * 60)
    print("RESPOSTA:")
    print(resultado["resposta"])
    print("\nTrechos usados (fonte | distância):")
    for t in resultado["trechos"]:
        preview = t["texto"][:70].replace("\n", " ")
        print(f"  • {t['fonte']} | {t['distancia']:.3f} | {preview}...")
    print("-" * 60)


def main():
    store = VectorStore()
    if store.count() == 0:
        print("Banco vazio. Rode primeiro: python -m scripts.index")
        return

    # Carrega modelos uma vez (o LLM demora na 1ª execução)
    rag = RAG(Embedder(), store, LLM())

    # Pergunta única passada por argumento
    if len(sys.argv) > 1:
        pergunta = " ".join(sys.argv[1:])
        mostrar(rag.responder(pergunta))
        return

    # Modo interativo
    print("\nRAG pronto. Digite sua pergunta (ou 'sair').")
    while True:
        try:
            pergunta = input("\n> ").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if pergunta.lower() in ("sair", "exit", "quit", ""):
            break
        mostrar(rag.responder(pergunta))


if __name__ == "__main__":
    main()
