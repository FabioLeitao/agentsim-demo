"""D0.1-1 a D0.1-3: contrato do workflow do GitHub Actions (desenho F0.1, ADR-012, ADR-023)."""

import re
import unittest
from pathlib import Path

import yaml

REPO = Path(__file__).resolve().parent.parent
WORKFLOW = REPO / ".github" / "workflows" / "ci.yml"
COMPOSE = "scripts/compose.sh -p agentsim-test -f compose.test.yaml"
GATE = "scripts/check-all.sh --no-build"
# Comandos que rodam teste, lint, pytest ou node (D0.1-3).
TEST_OR_LINT = re.compile(r"\b(pytest|ruff|node)\b")
FORBIDDEN = ("|| true", "continue-on-error", "set +e")


def load_workflow():
    if not WORKFLOW.is_file():
        raise AssertionError(f"workflow não existe: {WORKFLOW.relative_to(REPO)}")
    return yaml.safe_load(WORKFLOW.read_text(encoding="utf-8"))


def triggers(workflow):
    # O PyYAML (YAML 1.1) lê a chave `on:` como o booleano True.
    return workflow.get("on", workflow.get(True))


def all_steps(workflow):
    for job in workflow.get("jobs", {}).values():
        yield from job.get("steps", [])


class WorkflowContractTest(unittest.TestCase):
    def setUp(self):
        self.workflow = load_workflow()

    def test_d0_1_1_job_gatilhos_permissoes_e_concorrencia(self):
        """D0.1-1: job `testes`, gatilhos, paths-ignore, permissões e concorrência."""
        jobs = self.workflow.get("jobs", {})
        self.assertIn("testes", jobs)
        self.assertEqual(jobs["testes"].get("name"), "testes")

        on = triggers(self.workflow)
        self.assertIsInstance(on, dict)
        self.assertEqual(set(on), {"pull_request", "push"})

        push = on["push"]
        self.assertEqual(push.get("branches"), ["main"])
        self.assertEqual(push.get("paths-ignore"), ["docs/**", ".claude/agent-memory/**"])

        pull_request = on["pull_request"] or {}
        self.assertEqual(pull_request.get("branches"), ["main"])
        self.assertNotIn("paths-ignore", pull_request)
        self.assertNotIn("paths", pull_request)

        self.assertEqual(self.workflow.get("permissions"), {"contents": "read"})
        self.assertIs(self.workflow.get("concurrency", {}).get("cancel-in-progress"), True)

    def test_d0_1_2_acoes_fixadas_por_sha(self):
        """D0.1-2: todo `uses:` termina em @ e 40 caracteres hexadecimais."""
        uses = [step["uses"] for step in all_steps(self.workflow) if "uses" in step]
        self.assertTrue(uses, "o workflow não usa nenhuma ação")
        for ref in uses:
            with self.subTest(uses=ref):
                self.assertRegex(ref, r"@[0-9a-f]{40}$")

    def test_d0_1_3_portao_shell_bash_e_contencao(self):
        """D0.1-3: portão check-all, shell bash nos pipes, tudo no contêiner, nada que esconda falha."""
        steps = list(all_steps(self.workflow))
        runs = [step for step in steps if "run" in step]
        self.assertTrue(any(GATE in step["run"] for step in runs), f"nenhum passo roda {GATE}")

        for step in runs:
            command = step["run"]
            with self.subTest(step=step.get("name", command)):
                if "|" in command:
                    self.assertEqual(step.get("shell"), "bash")
                if GATE not in command:
                    for line in command.splitlines():
                        if TEST_OR_LINT.search(line):
                            self.assertIn(COMPOSE, line)
                for bad in FORBIDDEN:
                    self.assertNotIn(bad, command)

        for job_id, job in self.workflow.get("jobs", {}).items():
            with self.subTest(job=job_id):
                self.assertNotIn("continue-on-error", job)
        for step in steps:
            with self.subTest(step=step.get("name", step.get("uses"))):
                self.assertNotIn("continue-on-error", step)


if __name__ == "__main__":
    unittest.main()
