  """
Camada de EMBEDDING.

Responsável por transformar texto em vetores (listas de números).
É usada em dois momentos do RAG:
  1. Na indexação -> vetoriza os documentos da base
  2. Na busca     -> vetoriza a pergunta do usuário

REGRA DE OURO: o mesmo modelo nos dois lados, senão os vetores não
são comparáveis e a busca retorna lixo.
"""
from sentence_transformers import SentenceTransformer

from . import config


class Embedder:
    def __init__(self, model_name: str = config.EMBEDDING_MODEL):
        # Carrega o modelo uma vez (baixa do HF na 1ª execução).
        print(f"[embeddings] carregando modelo: {model_name} ...")
        self.model = SentenceTransformer(model_name)

    def encode(self, textos: list[str]) -> list[list[float]]:
        """Recebe uma lista de textos e devolve uma lista de vetores."""
        vetores = self.model.encode(textos, show_progress_bar=False)
        # Chroma espera listas de floats comuns (não arrays numpy)
        return vetores.tolist()
