from repositories.base_repository import execute, fetch_all

def inserir_item(venda_id, produto_id, quantidade, preco, custo, conn=None):
    return execute("""INSERT INTO venda_itens(venda_id,produto_id,quantidade,preco_unitario,custo_unitario_snapshot)
        VALUES (%s,%s,%s,%s,%s)""", (venda_id,produto_id,quantidade,preco,custo), conn)
    
def listar_venda_itens_por_venda_id(venda_id, conn=None):
    return fetch_all("SELECT * FROM venda_itens WHERE venda_id=%s", (venda_id,), conn)