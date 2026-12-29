"""Launch a local, isolated TLS service and call it from the built Worker."""
import os
from pathlib import Path
import secrets
import ssl
import subprocess
import tempfile
import threading
from wsgiref.simple_server import WSGIRequestHandler, make_server

from fixtures import ROOT, seed
from service import application


class QuietHandler(WSGIRequestHandler):
    def log_message(self, *_):
        pass


def main():
    with tempfile.TemporaryDirectory() as tmp:
        db, key, cert = (Path(tmp) / name for name in ("test.db", "key.pem", "cert.pem"))
        seed(db)
        subprocess.run(["openssl", "req", "-x509", "-newkey", "rsa:2048", "-nodes",
                        "-keyout", key, "-out", cert, "-days", "1", "-subj", "/CN=med123.test",
                        "-addext", "subjectAltName=DNS:med123.test"], check=True, capture_output=True)
        tls = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        tls.load_cert_chain(cert, key)
        credential = secrets.token_urlsafe(32)
        app = application(db, credential)
        with make_server("127.0.0.1", 0, app, handler_class=QuietHandler) as http:
            http.socket = tls.wrap_socket(http.socket, server_side=True)
            thread = threading.Thread(target=http.serve_forever, daemon=True)
            thread.start()
            try:
                env = {"PATH": os.environ["PATH"], "NODE_EXTRA_CA_CERTS": str(cert),
                       "PORT": str(http.server_port), "SERVICE_TOKEN": credential}
                subprocess.run(["node", ROOT / "worker-roundtrip.mjs"], env=env, check=True, timeout=30)
            finally:
                http.shutdown()
                thread.join()


if __name__ == "__main__":
    main()
