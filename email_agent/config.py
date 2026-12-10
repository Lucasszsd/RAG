"""
Configuração do agente de e-mail.

Lê valores de variáveis de ambiente (ou de um arquivo .env, sem
depender de biblioteca externa). NUNCA coloque senhas aqui no código:
elas vão no .env, que está no .gitignore.
"""
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent  # pasta do repo (RAG/)


# ------------------------------------------------------------------
# Leitor simples de .env (pra não depender de python-dotenv)
# ------------------------------------------------------------------
def _carregar_env():
    env_path = ROOT / ".env"
    if not env_path.exists():
        return
    for linha in env_path.read_text(encoding="utf-8").splitlines():
        linha = linha.strip()
        if not linha or linha.startswith("#") or "=" not in linha:
            continue
        chave, valor = linha.split("=", 1)
        os.environ.setdefault(chave.strip(), valor.strip())


_carregar_env()


def _bool(nome: str, padrao: bool) -> bool:
    return os.environ.get(nome, str(padrao)).lower() in ("1", "true", "yes", "sim")


# ------------------------------------------------------------------
# E-mail (IMAP para ler, SMTP para responder) - genérico
#   Gmail:   IMAP imap.gmail.com:993  | SMTP smtp.gmail.com:587
#            (exige "Senha de app", não a senha normal)
#   Outlook: IMAP outlook.office365.com:993 | SMTP smtp.office365.com:587
# ------------------------------------------------------------------
IMAP_HOST = os.environ.get("IMAP_HOST", "imap.gmail.com")
IMAP_PORT = int(os.environ.get("IMAP_PORT", "993"))
SMTP_HOST = os.environ.get("SMTP_HOST", "smtp.gmail.com")
SMTP_PORT = int(os.environ.get("SMTP_PORT", "587"))
EMAIL_USER = os.environ.get("EMAIL_USER", "")
EMAIL_PASS = os.environ.get("EMAIL_PASS", "")        # senha de app
POLL_SEGUNDOS = int(os.environ.get("POLL_SEGUNDOS", "60"))

# ------------------------------------------------------------------
# TRAVAS DE SEGURANÇA (começam ligadas = modo seguro)
# ------------------------------------------------------------------
# DRY_RUN=true -> NÃO envia de verdade, só mostra o que enviaria.
DRY_RUN = _bool("DRY_RUN", True)
# AUTO_SEND=true -> pode enviar automático (ainda respeita DRY_RUN).
AUTO_SEND = _bool("AUTO_SEND", True)
# Durante testes: só responde a estes remetentes (separados por vírgula).
# Vazio = sem restrição (use com cuidado!).
_test = os.environ.get("TEST_RECIPIENTS", "").strip()
TEST_RECIPIENTS = [e.strip().lower() for e in _test.split(",") if e.strip()]

# ------------------------------------------------------------------
# Modelos (backend trocável: 'stub' roda offline; 'ollama'/'st' usam IA real)
# ------------------------------------------------------------------
LLM_BACKEND = os.environ.get("LLM_BACKEND", "stub")      # stub | ollama
OLLAMA_URL = os.environ.get("OLLAMA_URL", "http://localhost:11434")
OLLAMA_MODEL = os.environ.get("OLLAMA_MODEL", "qwen2.5:1.5b")

EMBED_BACKEND = os.environ.get("EMBED_BACKEND", "stub")  # stub | ollama | st
EMBED_MODEL = os.environ.get("EMBED_MODEL", "sentence-transformers/all-MiniLM-L6-v2")
OLLAMA_EMBED_MODEL = os.environ.get("OLLAMA_EMBED_MODEL", "all-minilm")

# ------------------------------------------------------------------
# Categorias de problema e se podem ser respondidas automaticamente.
# auto_safe=False -> SEMPRE vai pro humano (ex.: jurídico).
# ------------------------------------------------------------------
CATEGORIAS = {
    "garantia":   {"auto_safe": True},
    "frete":      {"auto_safe": True},
    "pagamento":  {"auto_safe": True},
    "troca":      {"auto_safe": True},
    "horario":    {"auto_safe": True},
    "juridico":   {"auto_safe": False},
    "outro":      {"auto_safe": False},
}

# ------------------------------------------------------------------
# Portão de confiança (limiares de similaridade da busca, 0 a 1)
# ------------------------------------------------------------------
SCORE_MIN = float(os.environ.get("SCORE_MIN", "0.20"))   # abaixo disso -> humano
SCORE_AUTO = float(os.environ.get("SCORE_AUTO", "0.35")) # acima disso + seguro -> auto

# Arquivo com as soluções conhecidas (base de conhecimento do RAG)
BASE_SOLUCOES = ROOT / "data" / "base_conhecimento.md"

# Banco local de registros (log + fila manual)
DB_PATH = ROOT / "storage" / "emails.db"
