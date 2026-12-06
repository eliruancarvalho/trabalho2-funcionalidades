class DadosPedidoIncompletosError(Exception):
    pass


class PedidoRepository:
    def __init__(self, conexao):
        self.conexao = conexao

    def criar_cliente(self, nome):
        cursor = self.conexao.execute(
            "INSERT INTO clientes (nome) VALUES (?)", (nome,)
        )
        self.conexao.commit()
        return cursor.lastrowid

    def contar_pedidos_preparando(self):
        cursor = self.conexao.execute(
            "SELECT COUNT(*) FROM pedidos WHERE status = 'Preparando'"
        )
        return cursor.fetchone()[0]

    def salvar_pedido(self, cliente_id, sabor, preco, status):
        cursor = self.conexao.execute(
            "INSERT INTO pedidos (cliente_id, sabor, preco, status) VALUES (?, ?, ?, ?)",
            (cliente_id, sabor, preco, status),
        )
        self.conexao.commit()
        return cursor.lastrowid

    def atualizar_status(self, pedido_id, novo_status):
        self.conexao.execute(
            "UPDATE pedidos SET status = ? WHERE id = ?", (novo_status, pedido_id)
        )
        self.conexao.commit()

    def puxar_proximo_da_fila(self):
        self.conexao.execute("""
            UPDATE pedidos 
            SET status = 'Preparando' 
            WHERE id = (
                SELECT id FROM pedidos 
                WHERE status = 'Em espera' 
                ORDER BY id ASC 
                LIMIT 1
            )
        """)
        self.conexao.commit()




class PizzariaService:
    def __init__(self, repositorio):
        self.repositorio = repositorio

    def criar_pedido(self, nome_cliente, sabor, preco):
        
        if not nome_cliente or not sabor or not preco or preco <= 0:
            raise DadosPedidoIncompletosError("Dados incompletos!")

        cliente_id = self.repositorio.criar_cliente(nome_cliente)

    
        ativos = self.repositorio.contar_pedidos_preparando()
        status_inicial = "Em espera" if ativos > 0 else "Preparando"

        return self.repositorio.salvar_pedido(cliente_id, sabor, preco, status_inicial)

    def avancar_status_pedido(self, pedido_id, novo_status):
        self.repositorio.atualizar_status(pedido_id, novo_status)

        if novo_status == "Saiu para entrega":
            self.repositorio.puxar_proximo_da_fila()
            