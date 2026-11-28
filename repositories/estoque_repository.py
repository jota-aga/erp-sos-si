from repositories.base_repository import fetch_all, fetch_one, execute


def listar_saldos(conn=None):
    return fetch_all("""SELECT p.id, p.sku, p.nome, p.unidade, COALESCE(e.quantidade,0) AS quantidade,
        p.estoque_minimo, CASE WHEN COALESCE(e.quantidade,0) <= p.estoque_minimo THEN TRUE ELSE FALSE END AS estoque_baixo
        FROM produtos p LEFT JOIN estoque_saldos e ON e.produto_id=p.id WHERE p.ativo=TRUE ORDER BY p.nome""", conn=conn)


def listar_movimentacoes(limite=200, conn=None):
    return fetch_all("""SELECT m.id, m.ocorrido_em, p.nome AS produto, m.tipo, m.quantidade, m.saldo_apos,
        m.compra_id, m.venda_id, m.observacao FROM estoque_movimentacoes m JOIN produtos p ON p.id=m.produto_id
        ORDER BY m.ocorrido_em DESC LIMIT %s""", (limite,), conn)


def garantir_saldo(produto_id, quantidade=0, conn=None):
    execute("INSERT INTO estoque_saldos(produto_id, quantidade) VALUES (%s,%s) ON CONFLICT(produto_id) DO NOTHING", (produto_id, quantidade), conn)


def adicionar_quantidade(produto_id, quantidade, conn=None):
    return fetch_one("""INSERT INTO estoque_saldos(produto_id,quantidade) VALUES (%s,%s)
        ON CONFLICT(produto_id) DO UPDATE SET quantidade=estoque_saldos.quantidade+EXCLUDED.quantidade, atualizado_em=NOW()
        RETURNING quantidade""", (produto_id, quantidade), conn)['quantidade']


def bloquear_saldo(produto_id, conn=None):
    row = fetch_one("SELECT quantidade FROM estoque_saldos WHERE produto_id=%s FOR UPDATE", (produto_id,), conn)
    return row['quantidade'] if row else 0


def baixar_quantidade(produto_id, quantidade, conn=None):
    row = fetch_one("UPDATE estoque_saldos SET quantidade=quantidade-%s, atualizado_em=NOW() WHERE produto_id=%s RETURNING quantidade", (quantidade, produto_id), conn)
    return row['quantidade']

def registrar_movimentacao(produto_id, tipo, quantidade, saldo_apos, usuario_email=None, compra_id=None, venda_id=None, observacao=None, conn=None):
    return execute("""INSERT INTO estoque_movimentacoes(produto_id,tipo,quantidade,saldo_apos,compra_id,venda_id,observacao,usuario_email)
        VALUES (%s,%s,%s,%s,%s,%s,%s,%s)""",
        (produto_id,tipo,quantidade,saldo_apos,compra_id,venda_id,observacao,usuario_email), conn)
