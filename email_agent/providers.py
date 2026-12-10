"""
Providers de IA — trocáveis por configuração.

  - 'stub'   : roda OFFLINE, sem Hugging Face, sem Ollama. Usa regras
               simples. Serve para testar o FLUXO e aprender.
  - 'ollama' : usa um LLM de verdade rodando na VPS via Ollama.

Expõe duas capacidades que o pipeline precisa:
  - classificar(texto)  -> (categoria, confianca 0..1)
  - gerar(prompt)       -> texto da resposta
"""
import json
import re
import unicodedata
import urllib.request

from . import config


def _normalizar(texto: str) -> list[str]:
    texto = unicodedata.normalize("NFKD", texto)
    texto = "".join(c for c in texto if not unicodedata.combining(c))
    return re.findall(r"[a-z0-9]+", texto.lower())


# ------------------------------------------------------------------
# STUB (offline) — classifica por palavras-chave, gera de forma simples
# ------------------------------------------------------------------
PALAVRAS_CATEGORIA = {
    "garantia":  ["garantia", "defeito", "quebrou", "estragou", "conserto"],
    "frete":     ["frete", "entrega", "prazo", "chegou", "rastreio", "correio"],
    "pagamento": ["pagamento", "pagar", "boleto", "pix", "cartao", "parcela"],
    "troca":     ["troca", "trocar", "devolver", "devolucao", "arrependimento"],
    "horario":   ["horario", "horas", "atendem", "atendimento", "funciona", "aberto"],
    "juridico":  ["processo", "advogado", "juridico", "procon", "acao", "judicial"],
}


class StubLLM:
    def classificar(self, texto: str) -> tuple[str, float]:
        tokens = set(_normalizar(texto))
        melhor, pontos = "outro", 0
        for cat, palavras in PALAVRAS_CATEGORIA.items():
            acertos = sum(1 for p in palavras if p in tokens)
            if acertos > pontos:
                melhor, pontos = cat, acertos
        # confiança grosseira: quanto mais palavras bateram, mais confiante
        confianca = min(1.0, pontos / 2.0)
        return melhor, confianca

    def gerar(self, prompt: str, solucao: str, nome: str) -> str:
        saudacao = f"Olá{(' ' + nome) if nome else ''},"
        return (f"{saudacao}\n\n{solucao}\n\n"
                f"Qualquer dúvida, é só responder este e-mail.\n\n"
                f"Atenciosamente,\nEquipe de Atendimento")


# ------------------------------------------------------------------
# OLLAMA (real) — LLM local na VPS. Usa só a stdlib (urllib).
# ------------------------------------------------------------------
class OllamaLLM:
    def __init__(self):
        self.url = config.OLLAMA_URL.rstrip("/")
        self.model = config.OLLAMA_MODEL

    def _chat(self, mensagens: list[dict]) -> str:
        payload = json.dumps({
            "model": self.model, "messages": mensagens, "stream": False,
            "options": {"temperature": 0},
        }).encode()
        req = urllib.request.Request(
            f"{self.url}/api/chat", data=payload,
            headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=120) as resp:
            return json.loads(resp.read())["message"]["content"].strip()

    def classificar(self, texto: str) -> tuple[str, float]:
        cats = ", ".join(config.CATEGORIAS.keys())
        prompt = (f"Classifique o e-mail abaixo em UMA categoria: {cats}.\n"
                  f"Responda só com a categoria.\n\nE-mail:\n{texto}")
        resposta = self._chat([{"role": "user", "content": prompt}]).lower()
        cat = next((c for c in config.CATEGORIAS if c in resposta), "outro")
        return cat, (1.0 if cat != "outro" else 0.0)

    def gerar(self, prompt: str, solucao: str, nome: str) -> str:
        sistema = ("Você é um atendente educado. Responda ao cliente usando "
                   "APENAS a solução fornecida. Não invente informação.")
        usuario = (f"Cliente: {nome}\nSolução a usar:\n{solucao}\n\n"
                   f"Escreva uma resposta de e-mail curta e cordial.")
        return self._chat([
            {"role": "system", "content": sistema},
            {"role": "user", "content": usuario},
        ])


def get_llm():
    if config.LLM_BACKEND == "ollama":
        return OllamaLLM()
    return StubLLM()
