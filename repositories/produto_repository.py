from repositories.base_repository import fetch_all, fetch_one, execute

def listar(conn=None):
    return fetch_all(f"""SELECT p.id, p.sku, p.nome, c.nome AS categoria,p.categoria_id, p.unidade, p.volume_ml,
        p.custo_referencia, p.preco_venda, p.estoque_minimo, p.ativo, COALESCE(e.quantidade, 0) AS estoque
        FROM produtos p LEFT JOIN categorias c ON c.id=p.categoria_id
        LEFT JOIN estoque_saldos e ON e.produto_id=p.id ORDER BY p.nome""", conn)

def listar_ativos(conn=None):
    return fetch_all(f"""SELECT p.id, p.sku, p.nome, c.nome AS categoria, p.categoria_id, p.unidade, p.volume_ml,
            p.custo_referencia, p.preco_venda, p.estoque_minimo, p.ativo, COALESCE(e.quantidade, 0) AS estoque
            FROM produtos p LEFT JOIN categorias c ON c.id=p.categoria_id
            LEFT JOIN estoque_saldos e ON e.produto_id=p.id WHERE p.ativo = True ORDER BY p.nome""", conn)

def obter_ativo(produto_id, conn=None):
    return fetch_one("SELECT id, custo_referencia FROM produtos WHERE id=%s AND ativo=TRUE", (produto_id,), conn)

def obter_custo_referencia(produto_id):
    return execute("SELECT custo_referencia FROM produtos WHERE id=%s", (produto_id,))


def inserir(sku, nome, categoria_id, unidade, volume_ml, custo_referencia, preco_venda, estoque_minimo, ativo,conn=None):
    return execute("""INSERT INTO produtos(sku,nome,categoria_id,unidade,volume_ml,custo_referencia,preco_venda,estoque_minimo, ativo)
        VALUES (%s,%s,%s,%s,%s,%s,%s,%s, %s) RETURNING id""",
        (sku, nome, categoria_id, unidade, volume_ml, custo_referencia, preco_venda, estoque_minimo, ativo), conn, returning=True)


def atualizar_custo(produto_id, custo, conn=None):
    return execute("UPDATE produtos SET custo_referencia=%s WHERE id=%s", (custo, produto_id), conn)

def atualizar(
    produto_id, sku, nome, categoria_id,
    unidade, volume_ml, custo_referencia, preco_venda, estoque_minimo, ativo, conn=None
):
    return execute("""
                UPDATE produtos
                SET sku = %s,
                    nome = %s,
                    categoria_id = %s,
                    unidade = %s,
                    volume_ml = %s,
                    custo_referencia = %s,
                    preco_venda = %s,
                    estoque_minimo = %s,
                    ativo = %s
                WHERE id = %s
            """, (
                sku, nome, categoria_id, unidade,
                volume_ml, custo_referencia, preco_venda, estoque_minimo, ativo, produto_id
            ), conn)
    
def deletar(produto_id, conn=None):
    return execute("""
                DELETE FROM produtos
                WHERE id = %s
            """, (produto_id,), conn)
    
def obter_por_sku(sku, conn=None):
    return fetch_one("SELECT id, sku, nome, unidade, volume_ml custo_referencia, preco_venda, estoque_minimo, ativo FROM produtos WHERE sku=%s", (sku,), conn)

def listar_saldos(conn=None):
    return fetch_all("""SELECT p.id, p.sku, p.nome, p.unidade, COALESCE(e.quantidade,0) AS quantidade,
        p.estoque_minimo, CASE WHEN COALESCE(e.quantidade,0) <= p.estoque_minimo THEN TRUE ELSE FALSE END AS estoque_baixo
        FROM produtos p LEFT JOIN estoque_saldos e ON e.produto_id=p.id WHERE p.ativo=TRUE ORDER BY p.nome""", conn=conn)
