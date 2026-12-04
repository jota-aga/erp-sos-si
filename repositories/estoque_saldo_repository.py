from repositories.base_repository import fetch_all, fetch_one, execute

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
