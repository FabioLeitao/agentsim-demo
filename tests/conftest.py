"""Configuração comum da suíte (desenho F0.2, D0.2-10)."""

import pytest

import auth


@pytest.fixture(autouse=True)
def _isolated_auth_local(tmp_path, monkeypatch):
    """Aponta o auth.LOCAL, a pasta de credenciais do código, para uma pasta temporária.

    Vale para os testes em função do pytest e para os unittest.TestCase. Um
    patch.object(auth, "LOCAL", ...) do próprio teste continua valendo por cima.
    """
    monkeypatch.setattr(auth, "LOCAL", tmp_path / "agentsim-local")
