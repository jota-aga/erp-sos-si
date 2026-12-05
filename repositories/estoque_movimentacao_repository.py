from repositories.base_repository import execute, fetch_all

def listar_movimentacoes(limite=200, conn=None):
    return fetch_all("""SELECT m.id, m.ocorrido_em, p.nome AS produto, m.tipo, m.quantidade, m.saldo_apos,
        m.compra_id, m.venda_id, m.observacao FROM estoque_movimentacoes m JOIN produtos p ON p.id=m.produto_id
        ORDER BY m.ocorrido_em DESC LIMIT %s""", (limite,), conn)
    
def registrar_movimentacao(produto_id, tipo, quantidade, saldo_apos, usuario_email=None, compra_id=None, venda_id=None, observacao=None, conn=None):
    return execute("""INSERT INTO estoque_movimentacoes(produto_id,tipo,quantidade,saldo_apos,compra_id,venda_id,observacao,usuario_email)
        VALUES (%s,%s,%s,%s,%s,%s,%s,%s)""",
        (produto_id,tipo,quantidade,saldo_apos,compra_id,venda_id,observacao,usuario_email), conn)