"""
Execução do agente de e-mail.

Modos:
    python -m email_agent.run demo   # OFFLINE: processa e-mails de exemplo
    python -m email_agent.run        # AO VIVO: lê a caixa real e responde
    python -m email_agent.run fila   # mostra a fila manual

No modo 'demo' nada depende de rede: usa os backends 'stub' e e-mails
fictícios. É o jeito de ver o fluxo e o portão de confiança funcionando.
"""
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from email_agent import config
from email_agent.pipeline import Pipeline, Decisao
from email_agent.email_client import EmailClient, Mensagem
from email_agent.store import Store


EMOJI = {"auto": "✅ AUTO", "rascunho": "📝 RASCUNHO", "manual": "🙋 MANUAL"}


def _agir(cliente, store, msg: Mensagem, d: Decisao):
    print(f"   └─ [7] run._agir()                  -> {EMOJI[d.decisao]} "
          f"(cat={d.categoria}, score={d.score:.2f})")
    if d.decisao == "auto":
        cliente.enviar_resposta(msg.remetente, msg.assunto, d.resposta,
                                msg.message_id)
    elif d.decisao == "rascunho":
        print("   (rascunho pronto, aguardando revisão humana)")
    else:
        print("   (encaminhado para atendimento humano)")

    store.registrar(msg.message_id, msg.remetente, msg.assunto,
                    d.categoria, d.score, d.decisao, d.resposta)


def rodar_demo():
    print("=" * 60)
    print(f"DEMO — agente de e-mail (LLM={config.LLM_BACKEND}, "
          f"embed={config.EMBED_BACKEND})")
    print(f"AUTO_SEND={config.AUTO_SEND} | DRY_RUN={config.DRY_RUN} "
          f"| teste={config.TEST_RECIPIENTS or 'sem restrição'}")
    print("=" * 60)

    exemplos = [
        Mensagem("1", "<1>", "cliente@teste.com", "Ana", "Dúvida sobre garantia",
                 "Meu produto apresentou defeito, qual o prazo de garantia?"),
        Mensagem("2", "<2>", "cliente@teste.com", "Bruno", "Frete grátis?",
                 "Acima de quanto o frete é gratuito e qual o prazo de entrega?"),
        Mensagem("3", "<3>", "desconhecido@x.com", "Carla", "Proposta de parceria",
                 "Olá, gostaria de propor uma parceria comercial com voces."),
        Mensagem("4", "<4>", "cliente@teste.com", "Davi", "Ação judicial",
                 "Vou abrir um processo no procon por conta do atraso."),
    ]

    pipeline = Pipeline()
    cliente = EmailClient()
    store = Store()
    for msg in exemplos:
        print(f"\n┌─ E-mail: '{msg.assunto}' (de {msg.remetente})")
        print(f"   ├─ [1] email_client.buscar_nao_lidos() -> e-mail recebido")
        d = pipeline.processar(msg, verbose=True)
        _agir(cliente, store, msg, d)

    print("\n" + "=" * 60)
    print("Resumo das decisões:", store.resumo())


def rodar_ao_vivo():
    if not config.EMAIL_USER or not config.EMAIL_PASS:
        print("Configure EMAIL_USER e EMAIL_PASS no .env primeiro.")
        return
    pipeline = Pipeline()
    cliente = EmailClient()
    store = Store()
    print(f"Agente ao vivo. Checando a cada {config.POLL_SEGUNDOS}s. Ctrl+C para sair.")
    while True:
        try:
            novos = cliente.buscar_nao_lidos()
            for msg in novos:
                if store.ja_processado(msg.message_id):
                    continue
                _agir(cliente, store, msg, pipeline.processar(msg))
            time.sleep(config.POLL_SEGUNDOS)
        except KeyboardInterrupt:
            print("\nEncerrando.")
            break


def mostrar_fila():
    store = Store()
    fila = store.fila_manual()
    print(f"Fila manual: {len(fila)} e-mail(s)\n")
    for r in fila:
        print(f"[{r['decisao']}] {r['remetente']} | {r['categoria']} "
              f"| score={r['score']:.2f} | {r['assunto']}")


if __name__ == "__main__":
    modo = sys.argv[1] if len(sys.argv) > 1 else "ao-vivo"
    if modo == "demo":
        rodar_demo()
    elif modo == "fila":
        mostrar_fila()
    else:
        rodar_ao_vivo()
