
import sqlite3
import pytest

from pizzaria import (
    DadosPedidoIncompletosError,
    PedidoRepository,
    PizzariaService,
)


@pytest.fixture
def conexao_pizzaria():
    """Cria um banco SQLite isolado para cada teste."""
    conexao = sqlite3.connect(":memory:")

    conexao.execute("""
        CREATE TABLE clientes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome VARCHAR(255)
        )
    """)

    conexao.execute("""
        CREATE TABLE pedidos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            cliente_id INTEGER REFERENCES clientes(id),
            sabor VARCHAR(255),
            preco DECIMAL,
            status VARCHAR(50)
        )
    """)

    conexao.commit()
    yield conexao
    conexao.close()


@pytest.fixture
def servico(conexao_pizzaria):
    repositorio = PedidoRepository(conexao_pizzaria)
    return PizzariaService(repositorio)


def consultar_status(conexao, pedido_id):
    resultado = conexao.execute(
        "SELECT status FROM pedidos WHERE id = ?",
        (pedido_id,)
    ).fetchone()

    return resultado[0] if resultado else None


def contar_registros(conexao, tabela):
    return conexao.execute(
        f"SELECT COUNT(*) FROM {tabela}"
    ).fetchone()[0]


# CT01 - Primeiro pedido entra em preparação.
def test_primeiro_pedido_fica_em_preparacao(servico, conexao_pizzaria):
    pedido_id = servico.criar_pedido("Ana", "Marguerita", 40.0)

    assert consultar_status(conexao_pizzaria, pedido_id) == "Preparando"


# CT02 - Segundo pedido fica aguardando.
def test_segundo_pedido_fica_em_espera(servico, conexao_pizzaria):
    servico.criar_pedido("Ana", "Marguerita", 40.0)

    segundo_id = servico.criar_pedido("Bruno", "Calabresa", 38.0)

    assert consultar_status(conexao_pizzaria, segundo_id) == "Em espera"


# CT03 - Próximo pedido assume a preparação.
def test_proximo_pedido_assume_preparacao(servico, conexao_pizzaria):
    primeiro_id = servico.criar_pedido("Ana", "Marguerita", 40.0)
    segundo_id = servico.criar_pedido("Bruno", "Calabresa", 38.0)

    servico.avancar_status_pedido(primeiro_id, "Saiu para entrega")

    assert consultar_status(conexao_pizzaria, primeiro_id) == "Saiu para entrega"
    assert consultar_status(conexao_pizzaria, segundo_id) == "Preparando"


# CT04 - Fila respeita a ordem de chegada.
def test_fila_respeita_ordem_de_chegada(servico, conexao_pizzaria):
    primeiro = servico.criar_pedido("Ana", "Marguerita", 40.0)
    segundo = servico.criar_pedido("Bruno", "Calabresa", 38.0)
    terceiro = servico.criar_pedido("Carla", "Quatro queijos", 45.0)

    servico.avancar_status_pedido(primeiro, "Saiu para entrega")

    assert consultar_status(conexao_pizzaria, segundo) == "Preparando"
    assert consultar_status(conexao_pizzaria, terceiro) == "Em espera"

    servico.avancar_status_pedido(segundo, "Saiu para entrega")

    assert consultar_status(conexao_pizzaria, terceiro) == "Preparando"


# CT05 - Atualização de status é persistida.
def test_atualizacao_de_status_e_persistida(servico, conexao_pizzaria):
    pedido_id = servico.criar_pedido("Ana", "Marguerita", 40.0)

    servico.avancar_status_pedido(pedido_id, "Saiu para entrega")

    assert consultar_status(conexao_pizzaria, pedido_id) == "Saiu para entrega"


# CT06 - Nome vazio é rejeitado.
def test_nome_vazio_e_rejeitado_sem_gravar(servico, conexao_pizzaria):
    with pytest.raises(DadosPedidoIncompletosError):
        servico.criar_pedido("", "Marguerita", 40.0)

    assert contar_registros(conexao_pizzaria, "clientes") == 0
    assert contar_registros(conexao_pizzaria, "pedidos") == 0


# CT07 - Sabor vazio é rejeitado.
def test_sabor_vazio_e_rejeitado_sem_gravar(servico, conexao_pizzaria):
    with pytest.raises(DadosPedidoIncompletosError):
        servico.criar_pedido("Ana", "", 40.0)

    assert contar_registros(conexao_pizzaria, "clientes") == 0
    assert contar_registros(conexao_pizzaria, "pedidos") == 0


# CT08 - Preço ausente é rejeitado.
def test_preco_ausente_e_rejeitado(servico, conexao_pizzaria):
    with pytest.raises(DadosPedidoIncompletosError):
        servico.criar_pedido("Ana", "Marguerita", None)

    assert contar_registros(conexao_pizzaria, "pedidos") == 0


# CT09 - Preço igual a zero é rejeitado.
def test_preco_zero_e_rejeitado(servico, conexao_pizzaria):
    with pytest.raises(DadosPedidoIncompletosError):
        servico.criar_pedido("Ana", "Marguerita", 0)

    assert contar_registros(conexao_pizzaria, "pedidos") == 0


# CT10 - Preço negativo é rejeitado.
def test_preco_negativo_e_rejeitado(servico, conexao_pizzaria):
    with pytest.raises(DadosPedidoIncompletosError):
        servico.criar_pedido("Ana", "Marguerita", -5.0)

    assert contar_registros(conexao_pizzaria, "pedidos") == 0
