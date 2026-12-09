# Roadmap de Engenharia de IA

Mapa de conceitos para se tornar um Engenheiro de IA profissional, com
foco em **construir aplicações sobre modelos prontos** (não treinar do zero).

Legenda: ✅ já tocado neste projeto · 🔜 próximo passo natural · ⬜ a estudar

---

## 1. Fundamentos de LLM
- ✅ **Token / tokenização** — unidade que o modelo lê; custo é contado em tokens.
- ✅ **Embedding** — texto virado vetor; base da busca semântica.
- ✅ **Janela de contexto** — quanto o modelo enxerga de uma vez.
- ✅ **Parâmetros / tamanho** — relação direta com esforço computacional.
- ⬜ **Temperatura / top-p** — controle de aleatoriedade da resposta.
- ✅ **Modelo base vs. instruct/chat** — prever texto vs. seguir instruções.
- ✅ **Alucinação** — por que inventa; RAG é uma das mitigações.

## 2. Comunicação com o modelo
- ✅ **Prompt engineering** — zero-shot, few-shot, chain-of-thought.
- ✅ **System prompt** — papel, regras e formato de saída.
- ✅ **Context engineering** — o que colocar no contexto.
- ⬜ **Saída estruturada** — forçar JSON/schema pra integrar com código.

## 3. RAG
- ✅ **Chunking** — tamanho, sobreposição, estratégias.
- ✅ **Busca vetorial** — similaridade por cosseno, top-k.
- 🔜 **Busca híbrida** — vetorial + palavra-chave (BM25).
- 🔜 **Re-ranking** — reordenar resultados antes de responder.
- ✅ **Bancos vetoriais** — Chroma (usado); Qdrant, pgvector, FAISS.

## 4. Agentes e ferramentas
- ⬜ **Function calling / tool use** — LLM chamando funções.
- ⬜ **Agente** — loop de raciocínio + ação (ReAct).
- 🔜 **Orquestração** — LangChain / LangGraph (grafos com decisão e loop).
- ⬜ **MCP (Model Context Protocol)** — padrão pra conectar modelos a ferramentas.
- ⬜ **Memória** — curto prazo (contexto) vs. longo prazo (persistida).

## 5. Avaliação e qualidade
- 🔜 **Evals** — medir qualidade de forma sistemática.
- ⬜ **LLM-as-a-judge** — usar um LLM pra avaliar respostas.
- 🔜 **Métricas de RAG** — faithfulness, relevância, recall da recuperação.
- ⬜ **Golden dataset** — referência pra testar regressões.

## 6. Engenharia / produção
- 🔜 **Servir modelos** — FastAPI; inferência com Ollama, vLLM, TGI.
- ⬜ **Observabilidade** — logar prompts/respostas, custo, latência (Langfuse).
- ⬜ **Streaming** — resposta token a token.
- ⬜ **Caching** — de embeddings e de respostas.
- ✅ **Custo e latência** — pensar em $/1k tokens e tempo de resposta.
- ⬜ **Deploy** — Docker, secrets, escalabilidade.

## 7. Segurança e responsabilidade
- ⬜ **Prompt injection** — dados maliciosos virando instruções (risco nº 1).
- ⬜ **Guardrails** — limitar escopo, filtrar entrada/saída.
- ⬜ **Privacidade / PII** — cuidado com dado sensível em modelos externos.
- ⬜ **Ética / viés** — limitações e responsabilidade do que se entrega.

## 8. Customização avançada
- ⬜ **Fine-tuning** — ajustar modelo pronto; LoRA/QLoRA.
- ✅ **Quantização** — comprimir pra rodar local (4-bit, GGUF).
- ✅ **Fluxo de decisão** — prompt → RAG → fine-tuning → treinar do zero.

## 9. Base de ML/DL (bom ter)
- ⬜ Rede neural, treino vs. inferência, overfitting, noção de transformer.

---

## Como usar
Aprende-se **construindo**, não antes. Blocos 1–6 são o núcleo do dia a dia;
7 é obrigatório em produção; 8–9 são aprofundamento. Cada "próximo passo"
deste projeto (API, evals, re-ranking, LangGraph) cobre mais um conceito 🔜.

## Projetos de portfólio sugeridos
1. **RAG sobre documentos próprios** — este repositório.
2. **Agente com ferramentas** — LLM que usa 1–2 APIs e decide os passos.
3. **RAG com avaliação** — meça a qualidade e mostre os números.
