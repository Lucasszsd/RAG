"""
Camada do LLM (GERAÇÃO) - modelo local do Hugging Face.

Recebe um prompt (já enriquecido com o contexto recuperado) e
devolve a resposta em texto.
"""
from transformers import pipeline

from . import config


class LLM:
    def __init__(self, model_name: str = config.LLM_MODEL):
        print(f"[llm] carregando modelo: {model_name} (pode demorar na 1ª vez) ...")
        self.gerador = pipeline(
            "text-generation",
            model=model_name,
            # device_map="auto",  # descomente se tiver GPU
        )

    def generate(self, prompt: str) -> str:
        # Modelos "instruct" usam o formato de chat (role/content).
        mensagens = [{"role": "user", "content": prompt}]
        saida = self.gerador(
            mensagens,
            max_new_tokens=config.MAX_NEW_TOKENS,
            do_sample=False,  # respostas determinísticas (sem criatividade aleatória)
        )
        # A última mensagem gerada é a resposta do assistente.
        return saida[0]["generated_text"][-1]["content"].strip()
