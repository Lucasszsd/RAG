"""
DEMO OFFLINE do RAG — roda SEM Hugging Face e SEM instalar nada.
(usa apenas a biblioteca padrão do Python)

Objetivo: ver o FLUXO do RAG funcionando end-to-end quando o acesso ao
Hugging Face está bloqueado. Para isso, trocamos as duas peças pesadas
por substitutos leves, claramente marcados como "FAKE":

  - Embedding FAKE : em vez do modelo neural, um vetor simples por
                     contagem de palavras (bag-of-words com hashing).
  - LLM FAKE       : em vez de GERAR texto, respondemos de forma
                     EXTRATIVA (devolvemos o melhor trecho recuperado).

A estrutura dos 3 passos é EXATAMENTE a mesma do projeto real
(src/rag.py): retrieval -> augmented -> generation. Só as peças
internas mudam. Quando o HF estiver acessível, use o pipeline real.

Uso:
    python demo_offline.py
    python demo_offline.py "qual o prazo de garantia?"
"""
import sys
import math
import re
import unicodedata
from pathlib import Path

DATA_FILE = Path(__file__).parent / "data" / "base_conhecimento.md"
TOP_K = 2
DIM = 512  # dimensão do vetor "fake"


# ------------------------------------------------------------------
# Utilidades de texto
# ------------------------------------------------------------------
def normalizar(texto: str) -> list[str]:
    """Minúsculas, sem acento, só palavras — para comparar de forma justa."""
    texto = unicodedata.normalize("NFKD", texto)
    texto = "".join(c for c in texto if not unicodedata.combining(c))
    return re.findall(r"[a-z0-9]+", texto.lower())


# ------------------------------------------------------------------
# [EMBEDDING FAKE] texto -> vetor (bag-of-words com hashing)
# No projeto real isto seria o modelo do Hugging Face.
# ------------------------------------------------------------------
def embed_fake(texto: str) -> list[float]:
    vetor = [0.0] * DIM
    for palavra in normalizar(texto):
        idx = hash(palavra) % DIM
        vetor[idx] += 1.0
    # normaliza (deixa o vetor com comprimento 1) para a cosseno funcionar
    norma = math.sqrt(sum(x * x for x in vetor)) or 1.0
    return [x / norma for x in vetor]


def cosseno(a: list[float], b: list[float]) -> float:
    return sum(x * y for x, y in zip(a, b))


# ------------------------------------------------------------------
# Chunking: aqui quebramos por seção do markdown (cada "## " vira um chunk)
# ------------------------------------------------------------------
def chunk(texto: str) -> list[str]:
    partes = re.split(r"\n(?=##\s)", texto)
    return [p.strip() for p in partes if p.strip().startswith("##")]


# ------------------------------------------------------------------
# [LLM FAKE] geração extrativa: devolve o melhor trecho recuperado.
# No projeto real isto seria o LLM do Hugging Face escrevendo a resposta.
# ------------------------------------------------------------------
def gerar_fake(pergunta: str, trechos: list[dict]) -> str:
    if not trechos:
        return "Não encontrei nada na base."
    melhor = trechos[0]["texto"]
    # tira o cabeçalho "## Titulo" pra ficar mais limpo
    corpo = re.sub(r"^##\s.*\n", "", melhor).strip()
    return f"(resposta extrativa, baseada no trecho mais relevante)\n{corpo}"


def main():
    if not DATA_FILE.exists():
        print(f"Arquivo não encontrado: {DATA_FILE}")
        return

    # ---- PREPARAÇÃO (a "estante") -------------------------------
    texto = DATA_FILE.read_text(encoding="utf-8")
    chunks = chunk(texto)
    base = [{"texto": c, "vetor": embed_fake(c)} for c in chunks]
    print(f"[indexado] {len(base)} trechos da base (modo offline / FAKE)\n")

    def responder(pergunta: str) -> dict:
        # [1] RETRIEVAL: vetoriza a pergunta e ordena por similaridade
        vp = embed_fake(pergunta)
        ranal = sorted(base, key=lambda d: cosseno(vp, d["vetor"]), reverse=True)
        trechos = [
            {"texto": d["texto"], "score": cosseno(vp, d["vetor"])}
            for d in ranal[:TOP_K]
        ]
        # [2] AUGMENTED: (no real, montaríamos o prompt com estes trechos)
        # [3] GENERATION: aqui, versão FAKE/extrativa
        return {"resposta": gerar_fake(pergunta, trechos), "trechos": trechos}

    def mostrar(pergunta, r):
        print("=" * 60)
        print(f"PERGUNTA: {pergunta}")
        print("-" * 60)
        print(r["resposta"])
        print("\nTrechos recuperados (score | título):")
        for t in r["trechos"]:
            titulo = t["texto"].splitlines()[0]
            print(f"  • {t['score']:.3f} | {titulo}")
        print()

    # Pergunta única via argumento
    if len(sys.argv) > 1:
        p = " ".join(sys.argv[1:])
        mostrar(p, responder(p))
        return

    # Demonstração automática com algumas perguntas
    for p in [
        "qual o prazo de garantia?",
        "o frete é gratis?",
        "quais formas de pagamento vocês aceitam?",
        "até que horas vocês atendem no sábado?",
    ]:
        mostrar(p, responder(p))


if __name__ == "__main__":
    main()
