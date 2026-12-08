#!/bin/sh
# Portão local e do CI (F0.2, ADR-023): build da imagem de testes, ruff, node --check
# e a suíte, todos no contêiner de testes, e a conferência da árvore do git.
# Uso: scripts/check-all.sh [--no-build]
# Saída: 0 tudo certo e árvore limpa; 1 algum passo falhou; 3 passos certos e
# árvore suja; 2 erro de uso. Sem set -e: cada rc é guardado e entra no resultado.

usage() {
    echo "uso: scripts/check-all.sh [--no-build]" >&2
    exit 2
}

build=1
for arg in "$@"; do
    case "$arg" in
        --no-build) build=0 ;;
        *) usage ;;
    esac
done

root=$(cd "$(dirname "$0")/.." && pwd) || {
    echo "check-all: não achei a raiz do repositório" >&2
    exit 2
}
cd "$root" || exit 2

if ! command -v git >/dev/null 2>&1; then
    echo "check-all: precisa do git na máquina" >&2
    exit 2
fi
sha=$(git rev-parse HEAD 2>/dev/null) || sha=""
if [ -z "$sha" ]; then
    echo "check-all: $root não é um repositório git com commit" >&2
    exit 2
fi

compose() {
    sh "$root/scripts/compose.sh" -p agentsim-test -f compose.test.yaml "$@"
}

failed=0
if [ "$build" -eq 1 ]; then
    compose build testes
    rc=$?
    echo "check-all: build rc=$rc"
    if [ "$rc" -ne 0 ]; then
        failed=1
    fi
else
    echo "check-all: build pulado (--no-build)"
fi

if [ "$failed" -eq 0 ]; then
    compose run --rm testes ruff check .
    rc=$?
    echo "check-all: lint-python rc=$rc"
    [ "$rc" -eq 0 ] || failed=1

    # shellcheck disable=SC2016 # o laço roda no sh do contêiner, não aqui.
    compose run --rm testes sh -c 'for f in static/*.js; do node --check "$f" || exit 1; done'
    rc=$?
    echo "check-all: lint-js rc=$rc"
    [ "$rc" -eq 0 ] || failed=1

    compose run --rm testes
    rc=$?
    echo "check-all: suite rc=$rc"
    [ "$rc" -eq 0 ] || failed=1
fi

if ! dirty=$(git status --porcelain --untracked-files=all -- . ':(exclude).claude'); then
    dirty="(git status falhou)"
fi
if [ -z "$dirty" ]; then
    tree=limpa
else
    tree=suja
    echo "check-all: árvore com mudanças sem commit (o resultado não vale para o SHA):" >&2
    printf '%s\n' "$dirty" >&2
fi

if [ "$failed" -ne 0 ]; then
    result=1
elif [ "$tree" = suja ]; then
    result=3
else
    result=0
fi

echo "CHECK_ALL_SHA=$sha"
echo "CHECK_ALL_TREE=$tree"
echo "CHECK_ALL_EXIT=$result"
exit "$result"
