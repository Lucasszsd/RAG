"""
Armazenamento local (SQLite).

Guarda o registro de cada e-mail processado: categoria, confiança,
decisão tomada (auto / rascunho / manual) e a resposta gerada.

Serve para dois propósitos:
  1. Não processar o mesmo e-mail duas vezes (idempotência).
  2. Ser a FILA MANUAL: tudo que não foi respondido automático fica
     aqui esperando um humano.
E, de quebra, é a base para métricas/evals depois.
"""
import sqlite3
from datetime import datetime, timezone

from . import config


class Store:
    def __init__(self):
        config.DB_PATH.parent.mkdir(parents=True, exist_ok=True)
        self.conn = sqlite3.connect(config.DB_PATH)
        self.conn.row_factory = sqlite3.Row
        self._criar()

    def _criar(self):
        self.conn.execute("""
            CREATE TABLE IF NOT EXISTS emails (
                id           INTEGER PRIMARY KEY AUTOINCREMENT,
                message_id   TEXT UNIQUE,
                remetente    TEXT,
                assunto      TEXT,
                categoria    TEXT,
                score        REAL,
                decisao      TEXT,     -- auto | rascunho | manual
                resposta     TEXT,
                criado_em    TEXT
            )
        """)
        self.conn.commit()

    def ja_processado(self, message_id: str) -> bool:
        if not message_id:
            return False
        cur = self.conn.execute(
            "SELECT 1 FROM emails WHERE message_id = ?", (message_id,))
        return cur.fetchone() is not None

    def registrar(self, message_id, remetente, assunto,
                  categoria, score, decisao, resposta):
        self.conn.execute("""
            INSERT OR IGNORE INTO emails
            (message_id, remetente, assunto, categoria, score, decisao,
             resposta, criado_em)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (message_id, remetente, assunto, categoria, score, decisao,
              resposta, datetime.now(timezone.utc).isoformat()))
        self.conn.commit()

    def fila_manual(self) -> list[sqlite3.Row]:
        """E-mails que precisam de atenção humana (rascunho ou manual)."""
        cur = self.conn.execute(
            "SELECT * FROM emails WHERE decisao IN ('rascunho','manual') "
            "ORDER BY criado_em DESC")
        return cur.fetchall()

    def resumo(self) -> dict:
        cur = self.conn.execute(
            "SELECT decisao, COUNT(*) n FROM emails GROUP BY decisao")
        return {row["decisao"]: row["n"] for row in cur.fetchall()}
