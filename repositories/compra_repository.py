from repositories.base_repository import fetch_all, execute, fetch_one
from enums import movimentacao_status

def listar(conn=None):
    return fetch_all("""SELECT c.id, c.data_compra, f.razao_social AS fornecedor, c.total, c.status, c.numero_documento
        FROM compras c JOIN fornecedores f ON f.id=c.fornecedor_id ORDER BY c.data_compra DESC""", conn=conn)
    
def listar_compras_confirmadas_e_em_aberto(conn=None):
    return fetch_all("""
        SELECT c.id, c.data_compra, c.fornecedor_id, c.total, c.status, c.criado_por
        FROM compras c
        JOIN contas_financeiras conta ON conta.compra_id = c.id
        WHERE conta.status IN ('ABERTA', 'PARCIAL') AND c.status = 'CONFIRMADA'
        ORDER BY c.data_compra DESC
    """, conn=conn)

def inserir(fornecedor_id, documento, observacao, total, usuario_email, conn=None):
    return execute("INSERT INTO compras(fornecedor_id,numero_documento,observacao,total,criado_por) VALUES (%s,%s,%s,%s,%s) RETURNING id",
        (fornecedor_id, documento or None, observacao or None, total, usuario_email), conn, returning=True)

def atualizar_status(compra_id, status, conn=None):
    return execute("UPDATE compras SET status=%s WHERE id=%s", (status, compra_id), conn)

def atualizar_total(compra_id, total, conn=None):
    return execute("UPDATE compras SET total=%s WHERE id=%s", (total, compra_id), conn)

def obter_por_id_com_bloqueio(compra_id, conn=None):
    return fetch_one("SELECT id, data_compra, total, status, numero_documento, fornecedor_id FROM compras WHERE id=%s", (compra_id,), conn)

def atualizar(id, fornecedor_id, documento, observacao, total, conn=None):
    return execute("UPDATE compras SET fornecedor_id=%s, numero_documento=%s ,observacao=%s,total=%s WHERE id=%s RETURNING id",
        (fornecedor_id, documento or None, observacao or None, total, id), conn, returning=True)
