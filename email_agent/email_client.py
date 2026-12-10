"""
Cliente de e-mail GENÉRICO (IMAP para ler, SMTP para enviar).

Funciona com Gmail, Outlook ou qualquer servidor IMAP/SMTP — só muda
host/porta no .env. Nada de senha no código: vem tudo de config (.env).

Trava de segurança: se config.DRY_RUN estiver ligado, o envio NÃO
acontece de verdade — só imprime o que enviaria.
"""
import imaplib
import smtplib
import email
from email.header import decode_header, make_header
from email.mime.text import MIMEText
from email.utils import parseaddr, formataddr

from . import config


class Mensagem:
    """Representa um e-mail recebido, já com os campos extraídos."""
    def __init__(self, uid, message_id, remetente, nome, assunto, corpo):
        self.uid = uid
        self.message_id = message_id
        self.remetente = remetente      # e-mail puro
        self.nome = nome                # nome do remetente
        self.assunto = assunto
        self.corpo = corpo


def _decodificar(valor) -> str:
    if not valor:
        return ""
    try:
        return str(make_header(decode_header(valor)))
    except Exception:
        return valor


def _extrair_corpo(msg) -> str:
    """Pega o texto do e-mail (prefere text/plain)."""
    if msg.is_multipart():
        for parte in msg.walk():
            if parte.get_content_type() == "text/plain" and \
               "attachment" not in str(parte.get("Content-Disposition", "")):
                carga = parte.get_payload(decode=True)
                if carga:
                    return carga.decode(parte.get_content_charset() or "utf-8", "ignore")
        return ""
    carga = msg.get_payload(decode=True)
    return carga.decode(msg.get_content_charset() or "utf-8", "ignore") if carga else ""


class EmailClient:
    def buscar_nao_lidos(self, limite: int = 20) -> list[Mensagem]:
        """Conecta no IMAP e retorna os e-mails NÃO lidos."""
        imap = imaplib.IMAP4_SSL(config.IMAP_HOST, config.IMAP_PORT)
        imap.login(config.EMAIL_USER, config.EMAIL_PASS)
        imap.select("INBOX")
        _, dados = imap.search(None, "UNSEEN")
        ids = dados[0].split()[:limite]

        mensagens = []
        for uid in ids:
            _, bruto = imap.fetch(uid, "(RFC822)")
            msg = email.message_from_bytes(bruto[0][1])
            nome, addr = parseaddr(msg.get("From", ""))
            mensagens.append(Mensagem(
                uid=uid.decode(),
                message_id=msg.get("Message-ID", ""),
                remetente=addr.lower(),
                nome=_decodificar(nome),
                assunto=_decodificar(msg.get("Subject", "")),
                corpo=_extrair_corpo(msg).strip(),
            ))
        imap.logout()
        return mensagens

    def enviar_resposta(self, para: str, assunto: str, corpo: str,
                        in_reply_to: str = "") -> bool:
        """
        Envia (ou SIMULA, se DRY_RUN) uma resposta.
        Retorna True se enviou de verdade, False se foi simulação.
        """
        assunto_resp = assunto if assunto.lower().startswith("re:") else f"Re: {assunto}"

        if config.DRY_RUN:
            print("\n" + "~" * 60)
            print("DRY_RUN (NÃO enviado de verdade)")
            print(f"Para:    {para}")
            print(f"Assunto: {assunto_resp}")
            print(f"Corpo:\n{corpo}")
            print("~" * 60)
            return False

        msg = MIMEText(corpo, "plain", "utf-8")
        msg["From"] = formataddr(("Atendimento", config.EMAIL_USER))
        msg["To"] = para
        msg["Subject"] = assunto_resp
        if in_reply_to:
            msg["In-Reply-To"] = in_reply_to
            msg["References"] = in_reply_to

        with smtplib.SMTP(config.SMTP_HOST, config.SMTP_PORT) as smtp:
            smtp.starttls()
            smtp.login(config.EMAIL_USER, config.EMAIL_PASS)
            smtp.send_message(msg)
        return True
