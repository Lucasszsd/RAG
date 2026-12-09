# RAG Local — Perguntas e respostas sobre seus próprios documentos

Um sistema de **RAG (Retrieval-Augmented Generation)** que roda **100% local**,
usando modelos do Hugging Face. Faça perguntas em linguagem natural e receba
respostas fundamentadas nos **seus** documentos — sem treinar nenhum modelo.

> Projeto de estudo/portfólio, construído peça por peça para deixar claro
> onde cada parte do RAG entra.

## O que é RAG, em uma frase

Em vez de *ensinar* seus dados a um modelo (caro e trabalhoso), você guarda
os dados em um **banco vetorial** e, a cada pergunta, **recupera** os trechos
relevantes e os **entrega ao LLM** junto da pergunta. O modelo responde com
base nesse contexto.

```
MONTAR A ESTANTE (1x)            O RAG (a cada pergunta)
┌──────────────────────┐        ┌───────────────────────────────┐
│ documentos (data/)   │        │ pergunta                      │
│    ↓ embedder        │        │    ↓ embedder (o MESMO!)      │
│ vetores → banco      │        │ vetor → busca no banco   [1]  │
└──────────────────────┘        │    ↓ trechos recuperados      │
     scripts/index.py           │ cola no prompt           [2]  │
                                 │    ↓                          │
                                 │ LLM gera a resposta      [3]  │
                                 └───────────────────────────────┘
                                        scripts/ask.py
```

## Stack

| Peça | Ferramenta |
|---|---|
| Embeddings | `sentence-transformers/all-MiniLM-L6-v2` |
| Banco vetorial | ChromaDB (persistente em disco) |
| LLM (geração) | `Qwen/Qwen2.5-1.5B-Instruct` (HF, local) |

## Estrutura

```
RAG/
├── data/                  # seus documentos (.md / .txt) = base de conhecimento
├── src/
│   ├── config.py          # modelos, caminhos e parâmetros num só lugar
│   ├── embeddings.py      # texto  → vetor
│   ├── vector_store.py    # guardar e buscar vetores (Chroma)
│   ├── llm.py             # modelo de geração (Hugging Face)
│   └── rag.py             # NÚCLEO: junta retrieval + augment + generation
├── scripts/
│   ├── index.py           # indexa a base (roda 1x)
│   └── ask.py             # faz perguntas (o RAG rodando)
└── requirements.txt
```

## Como rodar

> ⚠️ Os modelos são baixados do Hugging Face na primeira execução.
> depois fica tudo em cache local e roda offline.

```bash
# 1. (recomendado) ambiente virtual
python -m venv .venv
.venv\Scripts\activate        # Windows
# source .venv/bin/activate   # Linux/Mac

# 2. dependências
pip install -r requirements.txt

# 3. indexar a base de conhecimento (data/)
python -m scripts.index

# 4. perguntar
python -m scripts.ask "Qual o prazo de garantia?"
# ou modo interativo:
python -m scripts.ask
```

## Usando seus próprios dados

Coloque seus arquivos `.md` ou `.txt` em `data/` e rode `python -m scripts.index`
de novo. Pronto — o RAG passa a responder sobre o seu conteúdo.

## Próximos passos

- [ ] Expor como API com FastAPI
- [ ] Avaliação (evals): medir se recupera o trecho certo e se a resposta é fiel
- [ ] Re-ranking dos resultados da busca
- [ ] Suporte a PDF na ingestão
- [ ] Interface web simples
