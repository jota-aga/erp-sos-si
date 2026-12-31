from repositories.base_repository import execute, fetch_all, fetch_one

def inserir_item(compra_id, produto_id, quantidade, custo, conn=None):
    return execute("INSERT INTO compra_itens(compra_id,produto_id,quantidade,custo_unitario) VALUES (%s,%s,%s,%s)", (compra_id,produto_id,quantidade,custo), conn)

def listar_compra_itens_por_compra_id(compra_id, conn=None):
    return fetch_all("SELECT compra_id,produto_id,quantidade,custo_unitario FROM compra_itens WHERE compra_id=%s", (compra_id,), conn)

def listar(conn=None):
    return fetch_all("""
        SELECT ci.id, ci.compra_id, c.data_compra, ci.produto_id, p.nome AS produto, ci.quantidade, ci.custo_unitario
        FROM compra_itens ci
        JOIN compras c ON c.id = ci.compra_id
        JOIN produtos p ON p.id = ci.produto_id
        ORDER BY c.data_compra DESC
    """, conn=conn)
    
def obter_por_id(id, conn=None):
    return fetch_one("SELECT id, compra_id,produto_id,quantidade,custo_unitario FROM compra_itens WHERE id=%s", (id,), conn)

def excluir(item_compra_id, conn=None):
    return execute("DELETE FROM compra_itens WHERE id=%s", (item_compra_id,), conn)

def excluir_por_compra_id(compra_id, conn=None):
    return execute("DELETE FROM compra_itens WHERE compra_id=%s", (compra_id,), conn)
