from repositories.base_repository import execute, fetch_all

def inserir_item(compra_id, produto_id, quantidade, custo, conn=None):
    return execute("INSERT INTO compra_itens(compra_id,produto_id,quantidade,custo_unitario) VALUES (%s,%s,%s,%s)", (compra_id,produto_id,quantidade,custo), conn)

def listar_compra_itens_por_compra_id(compra_id, conn=None):
    return fetch_all("SELECT compra_id,produto_id,quantidade,custo_unitario FROM compra_itens WHERE compra_id=%s", (compra_id,), conn)