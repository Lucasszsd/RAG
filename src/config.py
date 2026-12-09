"""
Configuração central do projeto.

Mantemos tudo que é "ajustável" em um só lugar. Em projetos reais isso
costuma vir de variáveis de ambiente (.env), mas para aprender deixamos
explícito e comentado aqui.
"""
from pathlib import Path

# ------------------------------------------------------------------
# Caminhos
# ------------------------------------------------------------------
# Raiz do projeto (a pasta rag-local/)
ROOT = Path(__file__).resolve().parent.parent

# Onde ficam os documentos que viram a base de conhecimento
DATA_DIR = ROOT / "data"

# Onde o banco vetorial (Chroma) salva os dados em disco
STORAGE_DIR = ROOT / "storage"

# ------------------------------------------------------------------
# Modelos (baixados do Hugging Face na 1ª vez, depois ficam em cache)
# ------------------------------------------------------------------
# Modelo de EMBEDDING: transforma texto em vetor.
# Precisa ser o MESMO na indexação e na busca.
# all-MiniLM-L6-v2 é pequeno, rápido e roda tranquilo em CPU.
EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"

# Modelo de GERAÇÃO (LLM): escreve a resposta final.
# Qwen2.5-1.5B-Instruct é leve e roda em CPU (devagar, mas funciona).
# Se tiver GPU, pode trocar por um modelo maior.
LLM_MODEL = "Qwen/Qwen2.5-1.5B-Instruct"

# ------------------------------------------------------------------
# Parâmetros do RAG
# ------------------------------------------------------------------
# Nome da "coleção" (como se fosse uma tabela) dentro do banco vetorial
COLLECTION_NAME = "base_conhecimento"

# Chunking: tamanho de cada pedaço de texto (em caracteres) e a
# sobreposição entre pedaços vizinhos (pra não cortar ideias no meio).
CHUNK_SIZE = 500
CHUNK_OVERLAP = 100

# Quantos trechos recuperar do banco por pergunta (top-k)
TOP_K = 3

# Limite de tokens que o LLM pode gerar na resposta
MAX_NEW_TOKENS = 300
