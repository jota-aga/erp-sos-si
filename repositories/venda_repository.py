from repositories.base_repository import fetch_all, fetch_one, execute

def listar(conn=None):
    return fetch_all("""SELECT v.id, v.data_venda, cl.nome AS cliente, v.total, v.status
        FROM vendas v JOIN clientes cl ON cl.id=v.cliente_id ORDER BY v.data_venda DESC""", conn=conn)
    
def listar_vendas_confirmadas_e_em_aberto(conn=None):
    return fetch_all("""
        SELECT v.id, v.data_venda, v.cliente_id, v.total, v.status, v.criado_por
        FROM vendas v
        JOIN contas_financeiras c ON c.venda_id = v.id
        WHERE c.status IN ('ABERTA', 'PARCIAL') AND v.status = 'CONFIRMADA'
        ORDER BY v.data_venda DESC
    """, conn=conn)

def inserir(cliente_id, observacao, total, usuario_email, conn=None):
    return execute("INSERT INTO vendas(cliente_id,observacao,total,criado_por) VALUES (%s,%s,%s,%s) RETURNING id",
        (cliente_id, observacao or None, total, usuario_email,), conn, returning=True)

def obter_por_id_com_bloqueio(venda_id, conn):
    return fetch_one("SELECT id, data_venda, total, status, cliente_id FROM vendas WHERE id=%s FOR UPDATE", (venda_id,), conn)

def atualizar_status(venda_id, status, conn):
    return execute("UPDATE vendas SET status=%s WHERE id=%s", (status, venda_id,), conn)

def atualizar_total(venda_id, total, conn):
    return execute("UPDATE vendas SET total=%s WHERE id=%s", (total, venda_id,), conn)

def atualizar(venda_id, cliente_id, observacao, total, conn):
    return execute("UPDATE vendas SET total=%s, cliente_id=%s, observacao=%s WHERE id=%s", (total, cliente_id, observacao, venda_id), conn)
