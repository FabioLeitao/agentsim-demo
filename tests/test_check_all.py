"""D0.2-12: scripts/check-all.sh, o portão local e do CI (desenho F0.2, ADR-023).

O `docker` e o `git` são falsos, numa pasta temporária no início do PATH: nada
de contêiner de verdade é construído nem rodado.
"""

import os
import stat
import subprocess
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
CHECK_ALL = REPO / "scripts" / "check-all.sh"
SHA = "0123456789abcdef0123456789abcdef01234567"
COMPOSE = "compose -p agentsim-test -f compose.test.yaml"

# O docker falso registra os argumentos e sai com o código pedido para o passo,
# reconhecido por argumento inteiro: build, ruff, sh (lint do JS) ou o run sem
# comando (a suíte).
FAKE_DOCKER = """#!/bin/sh
printf '%s\\n' "$*" >> "$FAKE_LOG"
step=suite
for arg in "$@"; do
    case "$arg" in
        build) step=build ;;
        ruff) step=ruff ;;
        sh) step=node ;;
    esac
done
eval "rc=\\${FAKE_RC_$step:-0}"
exit "$rc"
"""

FAKE_GIT = """#!/bin/sh
printf '%s\\n' "$*" >> "$FAKE_GIT_LOG"
case "$1" in
    rev-parse) echo "$FAKE_SHA" ;;
    status) printf '%s' "$FAKE_GIT_STATUS" ;;
esac
exit 0
"""


class CheckAllTests(unittest.TestCase):
    def setUp(self):
        self._folder = tempfile.TemporaryDirectory()
        self.dir = Path(self._folder.name)
        self.bin = self.dir / "bin"
        self.bin.mkdir()
        self.log = self.dir / "docker.log"
        self.git_log = self.dir / "git.log"
        for name, body in (("docker", FAKE_DOCKER), ("git", FAKE_GIT)):
            path = self.bin / name
            path.write_text(body)
            path.chmod(path.stat().st_mode | stat.S_IXUSR)

    def tearDown(self):
        self._folder.cleanup()

    def run_check(self, *args, status="", **rcs):
        env = dict(os.environ)
        env.update(
            PATH=f"{self.bin}{os.pathsep}{os.environ.get('PATH', '/usr/bin:/bin')}",
            FAKE_LOG=str(self.log),
            FAKE_GIT_LOG=str(self.git_log),
            FAKE_SHA=SHA,
            FAKE_GIT_STATUS=status,
        )
        for step, rc in rcs.items():
            env[f"FAKE_RC_{step}"] = str(rc)
        # Roda de outra pasta: o script vai sozinho para a raiz do repositório.
        return subprocess.run(
            [str(CHECK_ALL), *args],
            capture_output=True,
            text=True,
            env=env,
            cwd=self.dir,
            timeout=60,
        )

    def calls(self):
        return self.log.read_text().splitlines() if self.log.exists() else []

    def steps(self):
        names = []
        for call in self.calls():
            words = call.split()
            if "build" in words:
                names.append("build")
            elif "ruff" in words:
                names.append("ruff")
            elif "sh" in words:
                names.append("node")
            else:
                names.append("suite")
        return names

    def tail(self, result):
        return result.stdout.splitlines()[-3:]

    def test_D0_2_12_a_all_green_and_clean_tree(self):
        result = self.run_check()
        self.assertEqual(self.steps(), ["build", "ruff", "node", "suite"])
        for call in self.calls():
            self.assertTrue(call.startswith(COMPOSE + " "), call)
        self.assertIn("node --check", self.calls()[2])
        self.assertEqual(self.calls()[3], f"{COMPOSE} run --rm testes")
        self.assertEqual(
            self.tail(result),
            [f"CHECK_ALL_SHA={SHA}", "CHECK_ALL_TREE=limpa", "CHECK_ALL_EXIT=0"],
        )
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_D0_2_12_b_ruff_failure_still_runs_node_and_suite(self):
        result = self.run_check(ruff=1)
        self.assertEqual(self.steps(), ["build", "ruff", "node", "suite"])
        self.assertEqual(self.tail(result)[-1], "CHECK_ALL_EXIT=1")
        self.assertEqual(result.returncode, 1)

    def test_D0_2_12_c_suite_failure(self):
        result = self.run_check(suite=1)
        self.assertEqual(self.tail(result)[-1], "CHECK_ALL_EXIT=1")
        self.assertEqual(result.returncode, 1)

    def test_D0_2_12_d_build_failure_skips_run(self):
        result = self.run_check(build=1)
        self.assertEqual(self.steps(), ["build"])
        self.assertFalse(any(" run " in f" {call} " for call in self.calls()))
        self.assertEqual(result.returncode, 1)

    def test_D0_2_12_e_no_build(self):
        result = self.run_check("--no-build")
        self.assertEqual(self.steps(), ["ruff", "node", "suite"])
        self.assertIn("check-all: build pulado (--no-build)", result.stdout)
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_D0_2_12_f_dirty_tree(self):
        result = self.run_check(status="?? prova.txt\n")
        self.assertEqual(
            self.tail(result),
            [f"CHECK_ALL_SHA={SHA}", "CHECK_ALL_TREE=suja", "CHECK_ALL_EXIT=3"],
        )
        self.assertIn("?? prova.txt", result.stderr)
        self.assertEqual(result.returncode, 3)

    def test_D0_2_12_g_unknown_argument(self):
        result = self.run_check("--desconhecido")
        self.assertEqual(result.returncode, 2)
        self.assertIn("uso:", result.stderr.lower())
        self.assertEqual(self.calls(), [])
        self.assertNotIn("CHECK_ALL_EXIT", result.stdout)

    def test_D0_2_12_h_git_status_arguments(self):
        self.run_check()
        status_calls = [
            line.split() for line in self.git_log.read_text().splitlines() if line.startswith("status")
        ]
        self.assertEqual(len(status_calls), 1)
        for expected in ("--porcelain", "--untracked-files=all", ":(exclude).claude"):
            self.assertIn(expected, status_calls[0])


if __name__ == "__main__":
    unittest.main()
