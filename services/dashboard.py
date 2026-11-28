from repositories.base_repository import fetch_all


def resumo():
    sql = """SELECT
      (SELECT COALESCE(SUM(total),0) FROM vendas WHERE status='CONFIRMADA' AND data_venda >= date_trunc('month',CURRENT_DATE)) AS vendas_mes,
      (SELECT COUNT(*) FROM vendas WHERE status='CONFIRMADA' AND data_venda >= date_trunc('month',CURRENT_DATE)) AS quantidade_vendas_mes,
      (SELECT COALESCE(SUM(total),0) FROM compras WHERE status='CONFIRMADA' AND data_compra >= date_trunc('month',CURRENT_DATE)) AS compras_mes,
      (SELECT COALESCE(SUM(valor_original-valor_pago),0) FROM contas_financeiras WHERE tipo='RECEBER' AND status IN ('ABERTA','PARCIAL')) AS a_receber,
      (SELECT COALESCE(SUM(valor_original-valor_pago),0) FROM contas_financeiras WHERE tipo='PAGAR' AND status IN ('ABERTA','PARCIAL')) AS a_pagar,
      (SELECT COUNT(*) FROM produtos p LEFT JOIN estoque_saldos e ON e.produto_id=p.id WHERE p.ativo=TRUE AND COALESCE(e.quantidade,0)<=p.estoque_minimo) AS produtos_estoque_baixo"""
    return fetch_all(sql)[0]


def vendas_por_mes():
    return fetch_all("""SELECT TO_CHAR(date_trunc('month',data_venda),'YYYY-MM') AS mes, SUM(total) AS total
        FROM vendas WHERE status='CONFIRMADA' AND data_venda >= CURRENT_DATE - INTERVAL '12 months'
        GROUP BY date_trunc('month',data_venda) ORDER BY date_trunc('month',data_venda)""")


def produtos_mais_vendidos():
    return fetch_all("""SELECT p.nome, SUM(vi.quantidade) AS quantidade, SUM(vi.subtotal) AS faturamento
        FROM venda_itens vi JOIN vendas v ON v.id=vi.venda_id JOIN produtos p ON p.id=vi.produto_id
        WHERE v.status='CONFIRMADA' GROUP BY p.id,p.nome ORDER BY quantidade DESC LIMIT 10""")
