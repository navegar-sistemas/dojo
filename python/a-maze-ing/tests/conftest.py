"""Ligação da suíte com o pytest: passos, tags, python3 e estado."""

import signal
from collections.abc import Callable, Iterator

import pytest

from suporte.ambiente import problema_do_python3
from suporte.estado import Estado

pytest_plugins = [
    "step_defs.execucao",
    "step_defs.repositorio",
    "step_defs.analise_estatica",
    "step_defs.renderizacao",
    "step_defs.geracao",
    "step_defs.labirinto",
    "step_defs.analyzer",
    "step_defs.interacao",
    "step_defs.modulo",
    "step_defs.pacote",
    "step_defs.catalogo",
]

REFERENCIAS = ("pdf-", "md-", "regua-", "decisao-")

# Num job em segundo plano (``&``, ``nohup``, alguns CI) o SIGINT chega
# ignorado e os programas que a suíte inicia também o ignorariam, e os
# cenários de Ctrl+C falhariam culpando o programa. Com um tratador aqui,
# cada filho nasce com o SIGINT padrão.
if signal.getsignal(signal.SIGINT) is signal.SIG_IGN:
    signal.signal(signal.SIGINT, signal.default_int_handler)


def pytest_bdd_apply_tag(tag: str, function: Callable[..., object]) -> object:
    """Converte as tags dos .feature em marcadores do pytest.

    Args:
        tag: Tag do cenário, sem o "@".
        function: Função de teste gerada pelo pytest-bdd.

    Returns:
        True quando a tag foi tratada aqui; None para o pytest-bdd criar o
        marcador registrado no pyproject.toml.
    """
    if tag == "manual":
        pytest.mark.manual(function)
        pytest.mark.skip(reason="verificação manual")(function)
        return True
    if tag.startswith(REFERENCIAS):
        return True
    return None


@pytest.fixture(scope="session", autouse=True)
def python3_do_path() -> None:
    """Encerra a rodada quando o python3 do PATH não serve aos cenários."""
    problema = problema_do_python3()
    if problema is not None:
        pytest.exit(problema, returncode=pytest.ExitCode.USAGE_ERROR)


@pytest.fixture
def estado(tmp_path_factory: pytest.TempPathFactory) -> Iterator[Estado]:
    """Estado novo para cada cenário; desfaz os caminhos preparados no fim.

    Args:
        tmp_path_factory: Fábrica de pastas temporárias do pytest.

    Yields:
        O estado, com uma pasta de reserva própria.
    """
    novo = Estado(reserva=tmp_path_factory.mktemp("reserva"))
    yield novo
    novo.restaurar()
