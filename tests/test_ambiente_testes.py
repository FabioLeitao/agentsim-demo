"""Garantias do contêiner de testes (desenho F0.2, D0.2-2 a D0.2-5 e D0.2-8)."""

import errno
import os
import re
import socket
import stat
import subprocess
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
COMPOSE_SH = REPO / "scripts" / "compose.sh"
NO_CONTAINER = os.environ.get("AGENTSIM_TEST_CONTAINER") != "1"
NO_CONTAINER_REASON = "só vale no contêiner de testes (AGENTSIM_TEST_CONTAINER=1)"

SECRET_NAME = re.compile(r"KEY|TOKEN|SECRET|PASSWORD")
FAKE_PREFIXES = ("sk-test-", "test-")
# Variáveis com nome de segredo que não são segredo. Cada uma precisa do motivo.
SECRET_NAME_EXCEPTIONS = {
    # Impressão digital pública da chave que assina o Python, trazida pela
    # imagem python:3.12-slim-bookworm (conferido em 2026-12-08).
    "GPG_KEY": "impressão digital pública da chave de assinatura do Python",
    # O CrewAI grava TOKENIZERS_PARALLELISM=false no import
    # (crewai/knowledge/knowledge.py): configuração do tokenizador, não credencial.
    "TOKENIZERS_PARALLELISM": "configuração do tokenizador gravada pelo CrewAI no import",
}


class ContainerIsolationTests(unittest.TestCase):
    @unittest.skipIf(NO_CONTAINER, NO_CONTAINER_REASON)
    def test_D0_2_2_container_has_no_network(self):
        with self.assertRaises(OSError):
            socket.create_connection(("1.1.1.1", 53), timeout=2).close()

    @unittest.skipIf(NO_CONTAINER, NO_CONTAINER_REASON)
    def test_D0_2_3_source_is_read_only(self):
        source = Path("/src")
        self.assertTrue((source / "pyproject.toml").is_file(), "código não montado em /src")
        with self.assertRaises(OSError) as raised:
            (source / "escrita-proibida.txt").write_text("x")
        self.assertEqual(raised.exception.errno, errno.EROFS)

    @unittest.skipIf(NO_CONTAINER, NO_CONTAINER_REASON)
    def test_D0_2_4_only_fake_credentials_in_environment(self):
        leaked = sorted(
            name
            for name, value in os.environ.items()
            if SECRET_NAME.search(name)
            and name not in SECRET_NAME_EXCEPTIONS
            and not value.startswith(FAKE_PREFIXES)
        )
        self.assertEqual(leaked, [], "variável com nome de segredo e valor que não é falso")

    @unittest.skipIf(NO_CONTAINER, NO_CONTAINER_REASON)
    def test_D0_2_8_ruff_version_matches_dev_lock(self):
        lock = (REPO / "requirements-dev.lock").read_text()
        pinned = re.search(r"^ruff==(\S+)", lock, re.MULTILINE)
        self.assertIsNotNone(pinned, "ruff sem versão exata no requirements-dev.lock")
        result = subprocess.run(["ruff", "--version"], capture_output=True, text=True, check=True)
        self.assertEqual(result.stdout.split()[-1], pinned.group(1))


class ComposeWrapperTests(unittest.TestCase):
    """D0.2-5: scripts/compose.sh escolhe docker, wsl ou falha com 127."""

    def setUp(self):
        import tempfile

        self._folder = tempfile.TemporaryDirectory()
        self.bin = Path(self._folder.name)

    def tearDown(self):
        self._folder.cleanup()

    def fake(self, name):
        path = self.bin / name
        path.write_text('#!/bin/sh\necho "$@"\n')
        path.chmod(path.stat().st_mode | stat.S_IXUSR)

    def run_wrapper(self):
        # Só os falsos no PATH; /bin/sh é chamado pelo caminho absoluto.
        return subprocess.run(
            ["/bin/sh", str(COMPOSE_SH), "-p", "x", "ps"],
            capture_output=True,
            text=True,
            env={"PATH": str(self.bin)},
        )

    def test_D0_2_5_script_is_executable(self):
        self.assertTrue(os.access(COMPOSE_SH, os.X_OK))

    def test_D0_2_5_uses_docker_when_present(self):
        self.fake("docker")
        result = self.run_wrapper()
        self.assertEqual((result.returncode, result.stdout), (0, "compose -p x ps\n"))

    def test_D0_2_5_falls_back_to_wsl(self):
        self.fake("wsl")
        result = self.run_wrapper()
        self.assertEqual((result.returncode, result.stdout), (0, "docker compose -p x ps\n"))

    def test_D0_2_5_fails_with_127_without_docker(self):
        result = self.run_wrapper()
        self.assertEqual(result.returncode, 127)
        self.assertIn("Docker não encontrado: instale o Docker ou o Docker no WSL.", result.stderr)
        self.assertEqual(result.stdout, "")


if __name__ == "__main__":
    unittest.main()
