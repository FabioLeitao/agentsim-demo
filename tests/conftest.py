"""Configuração comum da suíte (desenho F0.2, D0.2-10; arquitetura, seção 7.2).

`servidor_aceitacao` inicia o servidor de verdade numa porta efêmera, com o estado
isolado numa pasta temporária e sem login. A aceitação importa o `server` só para
iniciá-lo; os testes falam com ele apenas por HTTP.
"""

import threading
from http.server import ThreadingHTTPServer

import pytest

import auth


@pytest.fixture(autouse=True)
def _isolated_auth_local(tmp_path, monkeypatch):
    """Aponta o auth.LOCAL, a pasta de credenciais do código, para uma pasta temporária.

    Vale para os testes em função do pytest e para os unittest.TestCase. Um
    patch.object(auth, "LOCAL", ...) do próprio teste continua valendo por cima.
    """
    monkeypatch.setattr(auth, "LOCAL", tmp_path / "agentsim-local")


@pytest.fixture
def servidor_aceitacao(tmp_path, monkeypatch):
    """URL base (sem barra final) de um servidor AgentSim isolado e sem login."""
    import server

    monkeypatch.delenv("AGENTSIM_LOGIN_FILE", raising=False)
    monkeypatch.delenv("AGENTSIM_PUBLIC_URL", raising=False)
    monkeypatch.setattr(auth, "LOCAL", tmp_path / "private")
    monkeypatch.setattr(server, "DB", tmp_path / "state.db")
    monkeypatch.setattr(server, "JOBS", {})

    app = ThreadingHTTPServer(("127.0.0.1", 0), server.Handler)
    thread = threading.Thread(target=app.serve_forever, daemon=True)
    thread.start()
    try:
        yield f"http://127.0.0.1:{app.server_port}"
    finally:
        app.shutdown()
        app.server_close()
        thread.join(timeout=5)
