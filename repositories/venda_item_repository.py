from repositories.base_repository import execute, fetch_all, fetch_one

def inserir_item(venda_id, produto_id, quantidade, preco, custo, conn=None):
    return execute("""INSERT INTO venda_itens(venda_id,produto_id,quantidade,preco_unitario,custo_unitario_snapshot)
        VALUES (%s,%s,%s,%s,%s)""", (venda_id,produto_id,quantidade,preco,custo), conn)
    
def listar_venda_itens_por_venda_id(venda_id, conn=None):
    return fetch_all("SELECT * FROM venda_itens WHERE venda_id=%s", (venda_id,), conn)

def listar(conn=None):
    return fetch_all("""SELECT vi.id, vi.venda_id, v.data_venda, produto_id, p.nome AS produto, vi.quantidade, vi.preco_unitario 
                     FROM venda_itens vi
                     JOIN vendas v ON v.id = vi.venda_id
                     JOIN produtos p ON p.id = vi.produto_id""", conn)
    
def obter_por_id(id, conn=None):
    return fetch_one("SELECT id, venda_id, produto_id, quantidade, preco_unitario FROM venda_itens WHERE id=%s",(id,), conn)

def excluir(id, conn=None):
    return execute("DELETE FROM venda_itens WHERE id = %s", (id,), conn)

def excluir_por_venda_id(venda_id, conn):
        return execute("DELETE FROM venda_itens WHERE venda_id=%s", (venda_id,), conn)
