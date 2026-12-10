"""
Base de conhecimento (o "R" do RAG) para o agente de e-mail.

Carrega as soluções conhecidas (data/base_conhecimento.md), quebra por
seção e, dada a pergunta do cliente, devolve o trecho mais parecido
junto de um SCORE de similaridade (0 a 1) — esse score é o que o
portão de confiança usa para decidir se responde ou escala.

Embedder trocável:
  - 'stub'   : vetor por contagem de palavras (offline, sem HF).
  - 'ollama' : modelo de embedding do Ollama (local, SEM HF).
  - 'st'     : modelo do Hugging Face (sentence-transformers, precisa de HF).
"""
import json
import math
import re
import unicodedata
import urllib.request

from . import config


def _normalizar(texto: str) -> list[str]:
    texto = unicodedata.normalize("NFKD", texto)
    texto = "".join(c for c in texto if not unicodedata.combining(c))
    return re.findall(r"[a-z0-9]+", texto.lower())


# ---- Embedder STUB (offline) -------------------------------------
class StubEmbedder:
    DIM = 512

    def encode_um(self, texto: str) -> list[float]:
        v = [0.0] * self.DIM
        for p in _normalizar(texto):
            v[hash(p) % self.DIM] += 1.0
        n = math.sqrt(sum(x * x for x in v)) or 1.0
        return [x / n for x in v]


# ---- Embedder OLLAMA (local, sem HF) -----------------------------
class OllamaEmbedder:
    def __init__(self):
        self.url = config.OLLAMA_URL.rstrip("/")
        self.model = config.OLLAMA_EMBED_MODEL

    def encode_um(self, texto: str) -> list[float]:
        payload = json.dumps({"model": self.model, "prompt": texto}).encode()
        req = urllib.request.Request(
            f"{self.url}/api/embeddings", data=payload,
            headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=60) as resp:
            return json.loads(resp.read())["embedding"]


# ---- Embedder REAL (Hugging Face) --------------------------------
class STEmbedder:
    def __init__(self):
        from sentence_transformers import SentenceTransformer  # import tardio
        self.model = SentenceTransformer(config.EMBED_MODEL)

    def encode_um(self, texto: str) -> list[float]:
        return self.model.encode([texto])[0].tolist()


def _get_embedder():
    if config.EMBED_BACKEND == "st":
        return STEmbedder()
    if config.EMBED_BACKEND == "ollama":
        return OllamaEmbedder()
    return StubEmbedder()


def _cosseno(a, b):
    # Cosseno "de verdade": normaliza pelos comprimentos, para o score
    # ficar em 0..1 em QUALQUER backend (o stub já vem normalizado, mas
    # Ollama/HF não — sem isto os limiares do portão não valeriam).
    dot = sum(x * y for x, y in zip(a, b))
    na = math.sqrt(sum(x * x for x in a)) or 1.0
    nb = math.sqrt(sum(x * x for x in b)) or 1.0
    return dot / (na * nb)


class Knowledge:
    def __init__(self):
        self.embedder = _get_embedder()
        texto = config.BASE_SOLUCOES.read_text(encoding="utf-8")
        secoes = [s.strip() for s in re.split(r"\n(?=##\s)", texto)
                  if s.strip().startswith("##")]
        self.base = [{"texto": s, "vetor": self.embedder.encode_um(s)}
                     for s in secoes]

    def buscar(self, pergunta: str) -> dict:
        """Retorna o trecho mais relevante + score (0 a 1)."""
        vp = self.embedder.encode_um(pergunta)
        melhor, melhor_score = None, -1.0
        for item in self.base:
            s = _cosseno(vp, item["vetor"])
            if s > melhor_score:
                melhor, melhor_score = item, s
        corpo = re.sub(r"^##\s.*\n", "", melhor["texto"]).strip()
        titulo = melhor["texto"].splitlines()[0].lstrip("# ").strip()
        return {"titulo": titulo, "solucao": corpo, "score": melhor_score}
