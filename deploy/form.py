"""Contact form of sashadith.com: takes a POST from the page and mails it to the office mailbox.
Runs behind nginx on 127.0.0.1 only. Stores nothing and logs no message content."""
import json, os, re, smtplib, ssl, sys
from email.message import EmailMessage
from email.utils import formatdate, make_msgid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs

TO = os.environ.get("FORM_TO", "office@sashadith.com")
SENDER = os.environ.get("FORM_FROM", "website@form.sashadith.com")
HOSTS = os.environ.get("FORM_MX", "mx1.hostinger.com:25,mx2.hostinger.com:25").split(",")
HELO = os.environ.get("FORM_HELO", "srv1758724.hstgr.cloud")
TLS = os.environ.get("FORM_TLS", "1") == "1"
ORIGINS = {"https://sashadith.com"} | set(filter(None, os.environ.get("FORM_ORIGIN", "").split(",")))
MAIL = re.compile(r"[^\s@<>(),;:\"\\]{1,64}@[A-Za-z0-9.-]{1,190}\.[A-Za-z]{2,24}")


def clean(value, limit, lines=False):
    value = str(value or "").replace("\r\n", "\n").replace("\r", "\n")
    value = "".join(c for c in value if c.isprintable() or (lines and c in "\n\t"))
    return value.strip()[:limit]


def build(name, mail, text):
    m = EmailMessage()
    m["From"] = f"sashadith.com <{SENDER}>"
    m["To"] = TO
    m["Reply-To"] = mail
    m["Subject"] = f"Website message from {name}"
    m["Date"] = formatdate(localtime=True)
    m["Message-ID"] = make_msgid(domain=SENDER.split("@")[1])
    m.set_content(f"{text}\n\n--\nName: {name}\nEmail: {mail}\nSent with the contact form on sashadith.com\n")
    return m


def send(message):
    error = None
    for host in HOSTS:
        name, port = host.rsplit(":", 1)
        try:
            with smtplib.SMTP(name, int(port), local_hostname=HELO, timeout=12) as s:
                if TLS:
                    s.starttls(context=ssl.create_default_context())
                s.send_message(message)
            return
        except (OSError, smtplib.SMTPException) as e:
            error = e
            print(f"mail to {name} failed: {type(e).__name__} {getattr(e, 'smtp_code', '')} "
                  f"{getattr(e, 'smtp_error', e) if isinstance(e, smtplib.SMTPResponseException) else ''}", file=sys.stderr, flush=True)
    raise error


class Handler(BaseHTTPRequestHandler):
    server_version, sys_version = "form", ""
    timeout = 15

    def answer(self, code, **data):
        body = json.dumps(data).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        size = int(self.headers.get("Content-Length") or 0) if (self.headers.get("Content-Length") or "0").isdigit() else 0
        if self.path != "/api/contact" or not 0 < size <= 65536:
            return self.answer(400, ok=False)
        if self.headers.get("Origin") not in ORIGINS:
            return self.answer(403, ok=False)
        form = {k: v[0] for k, v in parse_qs(self.rfile.read(size).decode("utf-8", "replace"), max_num_fields=10).items()}
        if form.get("website"):  # hidden field that only bots fill in
            return self.answer(200, ok=True)
        name, mail = clean(form.get("name"), 120), clean(form.get("email"), 254)
        text = clean(form.get("text"), 8000, lines=True)
        if not name or not text or not MAIL.fullmatch(mail):
            return self.answer(422, ok=False)
        try:
            send(build(name, mail, text))
        except Exception:
            return self.answer(502, ok=False)
        self.answer(200, ok=True)

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    ThreadingHTTPServer(("127.0.0.1", int(os.environ.get("FORM_PORT", "3310"))), Handler).serve_forever()
