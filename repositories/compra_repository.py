from repositories.base_repository import fetch_all, execute, fetch_one
from enums import movimentacao_status


def listar(conn=None):
    return fetch_all("""SELECT c.id, c.data_compra, f.razao_social AS fornecedor, c.total, c.status, c.numero_documento
        FROM compras c JOIN fornecedores f ON f.id=c.fornecedor_id ORDER BY c.data_compra DESC""", conn=conn)


def inserir(fornecedor_id, documento, observacao, total, usuario_email, conn=None):
    return execute("INSERT INTO compras(fornecedor_id,numero_documento,observacao,total,criado_por) VALUES (%s,%s,%s,%s,%s) RETURNING id",
        (fornecedor_id, documento or None, observacao or None, total, usuario_email), conn, returning=True)


def inserir_item(compra_id, produto_id, quantidade, custo, conn=None):
    return execute("INSERT INTO compra_itens(compra_id,produto_id,quantidade,custo_unitario) VALUES (%s,%s,%s,%s)", (compra_id,produto_id,quantidade,custo), conn)

def listar_compra_itens_por_compra_id(compra_id, conn=None):
    return fetch_all("SELECT compra_id,produto_id,quantidade,custo_unitario FROM compra_itens WHERE compra_id=%s", (compra_id,), conn)

def atualizar_status(compra_id, status, conn=None):
    return execute("UPDATE compras SET status=%s WHERE id=%s", (status, compra_id), conn)

def obter_por_id_com_bloqueio(compra_id, conn=None):
    return fetch_one("SELECT id, data_compra, total, status, numero_documento FROM compras WHERE id=%s", (compra_id,), conn)
