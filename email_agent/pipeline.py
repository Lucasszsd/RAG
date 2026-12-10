"""
PIPELINE — junta todas as peças e aplica o PORTÃO DE CONFIANÇA.

Fluxo por e-mail:
    classificar -> buscar solução (RAG) -> PORTÃO -> agir

O portão decide entre 3 caminhos:
    'auto'     -> confiante e categoria segura: responde sozinho
    'rascunho' -> tem resposta, mas precisa de revisão humana
    'manual'   -> sem resposta boa / categoria sensível: só humano
"""
from dataclasses import dataclass

from . import config
from .knowledge import Knowledge
from .providers import get_llm
from .email_client import Mensagem


@dataclass
class Decisao:
    categoria: str
    score: float
    decisao: str          # auto | rascunho | manual
    motivo: str
    resposta: str


class Pipeline:
    def __init__(self):
        self.llm = get_llm()
        self.kb = Knowledge()

    def _portao(self, categoria: str, score: float, para: str) -> tuple[str, str]:
        """Aplica as camadas de confiança. Retorna (decisao, motivo)."""
        cfg = config.CATEGORIAS.get(categoria, {"auto_safe": False})

        # Camada 1: não sei a categoria OU a busca não achou nada bom
        if categoria == "outro" or score < config.SCORE_MIN:
            return "manual", f"sem correspondência confiável (score={score:.2f})"

        # Camada 2: categoria sensível (ex.: jurídico) nunca é automática
        if not cfg["auto_safe"]:
            return "manual", f"categoria '{categoria}' exige humano"

        # Camada 3: durante testes, só auto para remetentes da lista
        if config.TEST_RECIPIENTS and para.lower() not in config.TEST_RECIPIENTS:
            return "rascunho", "remetente fora da lista de teste"

        # Camada 4: precisa de alta similaridade E auto-envio ligado
        if config.AUTO_SEND and score >= config.SCORE_AUTO:
            return "auto", f"confiante (score={score:.2f})"

        return "rascunho", f"confiança média (score={score:.2f})"

    def processar(self, msg: Mensagem, verbose: bool = False) -> Decisao:
        texto = f"{msg.assunto}\n{msg.corpo}"

        def log(passo, func, detalhe):
            if verbose:
                print(f"   ├─ [{passo}] {func:<28} -> {detalhe}")

        # [3] classificar  (providers.py · classificar)
        categoria, conf = self.llm.classificar(texto)
        log(3, "providers.classificar()", f"categoria={categoria}")
        # [4] RAG: buscar a melhor solução  (knowledge.py · buscar)
        achado = self.kb.buscar(texto)
        score = achado["score"]
        log(4, "knowledge.buscar()", f"titulo='{achado['titulo']}' score={score:.2f}")
        # [5] portão de confiança  (pipeline.py · _portao)
        decisao, motivo = self._portao(categoria, score, msg.remetente)
        log(5, "pipeline._portao()", f"decisao={decisao} ({motivo})")
        # [6] gerar a resposta (mesmo no rascunho, deixamos pronta)
        if decisao == "manual":
            resposta = ""
            log(6, "providers.gerar()", "pulado (vai pro humano)")
        else:
            resposta = self.llm.gerar(texto, achado["solucao"], msg.nome)
            log(6, "providers.gerar()", f"{len(resposta)} caracteres gerados")

        return Decisao(categoria, score, decisao, motivo, resposta)
