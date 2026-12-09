"""
NÚCLEO DO RAG.

Aqui os três passos acontecem JUNTOS, a cada pergunta. Este arquivo é
o "coração" do projeto - o que de fato transforma uma base indexada
num sistema de RAG.

    [1] RETRIEVAL  - vetoriza a pergunta e busca os trechos no banco
    [2] AUGMENTED  - monta o prompt colando os trechos no contexto
    [3] GENERATION - o LLM gera a resposta com base nesse contexto
"""
from .embeddings import Embedder
from .vector_store import VectorStore
from .llm import LLM
from . import config


# Template do prompt: instrui o modelo a usar SÓ o contexto.
# Isso reduz alucinação e mantém as respostas fiéis à base.
PROMPT_TEMPLATE = """Você é um assistente que responde APENAS com base no contexto fornecido.
Se a resposta não estiver no contexto, diga "Não encontrei essa informação na base."

Contexto:
{contexto}

Pergunta: {pergunta}
Resposta:"""


class RAG:
    def __init__(self, embedder: Embedder, store: VectorStore, llm: LLM):
        self.embedder = embedder
        self.store = store
        self.llm = llm

    def responder(self, pergunta: str, top_k: int = config.TOP_K) -> dict:
        # [1] RETRIEVAL -----------------------------------------------
        # Vetoriza a pergunta com o MESMO embedder da indexação.
        vetor = self.embedder.encode([pergunta])[0]
        trechos = self.store.search(vetor, top_k=top_k)

        # [2] AUGMENTED -----------------------------------------------
        contexto = "\n\n".join(
            f"[{i+1}] {t['texto']}" for i, t in enumerate(trechos)
        )
        prompt = PROMPT_TEMPLATE.format(contexto=contexto, pergunta=pergunta)

        # [3] GENERATION ----------------------------------------------
        resposta = self.llm.generate(prompt)

        # Devolvemos também os trechos usados: transparência é parte
        # de um RAG profissional (dá pra auditar de onde veio a resposta).
        return {"resposta": resposta, "trechos": trechos}
