"""Fixtures compartilhadas (arquitetura, seção 7.2).

`servidor_aceitacao` inicia o servidor de verdade numa porta efêmera, com o estado
isolado numa pasta temporária e sem login. A aceitação importa o `server` só para
iniciá-lo; os testes falam com ele apenas por HTTP.
"""

import threading
from http.server import ThreadingHTTPServer

import pytest


def pytest_configure(config):
    # A F0.2 registra o marcador no pyproject.toml; registrar aqui também é inofensivo
    # e mantém `--strict-markers` válido enquanto a F0.2 não entra no main.
    config.addinivalue_line("markers", "aceitacao: teste de aceitação de caixa-preta do QA")


@pytest.fixture
def servidor_aceitacao(tmp_path, monkeypatch):
    """URL base (sem barra final) de um servidor AgentSim isolado e sem login."""
    import auth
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
