"""Garantias do contêiner de testes (desenho F0.2, D0.2-2 a D0.2-5, D0.2-8 a D0.2-11 e D0.2-13)."""

import errno
import os
import re
import socket
import stat
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import pytest

import auth

REPO = Path(__file__).resolve().parent.parent
COMPOSE_SH = REPO / "scripts" / "compose.sh"
NO_CONTAINER = os.environ.get("AGENTSIM_TEST_CONTAINER") != "1"
NO_CONTAINER_REASON = "só vale no contêiner de testes (AGENTSIM_TEST_CONTAINER=1)"

SECRET_NAME = re.compile(r"KEY|TOKEN|SECRET|PASSWORD", re.IGNORECASE)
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
        self.assertEqual(set(os.listdir("/sys/class/net")), {"lo"})
        # Sem rede, a recusa é imediata (ENETUNREACH); um timeout indicaria rede
        # só filtrada, e TimeoutError também é OSError.
        with self.assertRaises(OSError) as raised:
            socket.create_connection(("1.1.1.1", 53), timeout=2).close()
        self.assertNotIsInstance(raised.exception, TimeoutError)

    @unittest.skipIf(NO_CONTAINER, NO_CONTAINER_REASON)
    def test_D0_2_3_source_is_read_only(self):
        source = Path("/src")
        self.assertTrue((source / "pyproject.toml").is_file(), "código não montado em /src")
        probe = source / "escrita-proibida.txt"
        # Se a escrita passar (montagem com escrita por engano), não deixa o
        # arquivo no repositório.
        self.addCleanup(lambda: probe.unlink() if probe.exists() else None)
        with self.assertRaises(OSError) as raised:
            probe.write_text("x")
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
        assert pinned is not None, "ruff sem versão exata no requirements-dev.lock"
        result = subprocess.run(["ruff", "--version"], capture_output=True, text=True, check=True)
        self.assertEqual(result.stdout.split()[-1], pinned.group(1))

    @unittest.skipIf(NO_CONTAINER, NO_CONTAINER_REASON)
    def test_D0_2_8_ruff_check_passes(self):
        result = subprocess.run(["ruff", "check", "."], cwd=REPO, capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    @unittest.skipIf(NO_CONTAINER, NO_CONTAINER_REASON)
    def test_D0_2_9_tmp_is_tmpfs_without_noexec(self):
        lines = [line.split() for line in Path("/proc/mounts").read_text().splitlines()]
        tmp = [fields for fields in lines if fields[1] == "/tmp"]
        self.assertTrue(tmp, "/tmp não está montado no contêiner")
        fields = tmp[-1]
        self.assertEqual(fields[2], "tmpfs")
        self.assertNotIn(
            "noexec",
            fields[3].split(","),
            'o /tmp do contêiner está com noexec: confira o `tmpfs: ["/tmp:exec"]` '
            "do compose.test.yaml (ADR-022)",
        )

    @unittest.skipIf(NO_CONTAINER, NO_CONTAINER_REASON)
    def test_D0_2_11_dotenv_is_not_loaded(self):
        with tempfile.TemporaryDirectory() as folder:
            Path(folder, ".env").write_text("AGENTSIM_SONDA_DOTENV=vazou\n")
            result = subprocess.run(
                [
                    sys.executable,
                    "-c",
                    "import litellm, os; print(os.environ.get('AGENTSIM_SONDA_DOTENV'))",
                ],
                cwd=folder,
                capture_output=True,
                text=True,
                timeout=120,
            )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.strip().splitlines()[-1], "None")

    def test_D0_2_13_gitattributes_forces_lf_in_shell_scripts(self):
        lines = (REPO / ".gitattributes").read_text().splitlines()
        self.assertIn("*.sh text eol=lf", [line.strip() for line in lines])


class ComposeWrapperTests(unittest.TestCase):
    """D0.2-5: scripts/compose.sh escolhe docker, wsl ou falha com 127."""

    def setUp(self):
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


def _inside(path, folder):
    return Path(path).resolve().is_relative_to(Path(folder).resolve())


def test_D0_2_10_auth_local_is_temporary_in_pytest_function(tmp_path):
    """D0.2-10: um teste em função do pytest vê o auth.LOCAL numa pasta temporária."""
    assert not _inside(auth.LOCAL, Path(auth.__file__).resolve().parent)
    assert _inside(auth.LOCAL, tmp_path)


class AuthLocalIsolationTests(unittest.TestCase):
    """D0.2-10: um teste num unittest.TestCase também vê o auth.LOCAL temporário."""

    @pytest.fixture(autouse=True)
    def _tmp_path(self, tmp_path):
        self.tmp_path = tmp_path

    def test_D0_2_10_auth_local_is_temporary_in_testcase(self):
        self.assertFalse(_inside(auth.LOCAL, Path(auth.__file__).resolve().parent))
        self.assertTrue(_inside(auth.LOCAL, self.tmp_path))


if __name__ == "__main__":
    unittest.main()
