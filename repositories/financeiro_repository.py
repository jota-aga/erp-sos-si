from repositories.base_repository import fetch_all, fetch_one, execute
from enums import status_conta_financeira


def listar_contas(tipo=None, conn=None):
    sql = "SELECT id,tipo,origem,descricao,contraparte,valor_original,valor_pago,(valor_original-valor_pago) AS saldo,vencimento,status,criado_em FROM contas_financeiras"
    params = ()
    if tipo:
        sql += " WHERE tipo=%s"
        params = (tipo,)
    sql += " ORDER BY vencimento, id DESC"
    return fetch_all(sql, params, conn)


def listar_movimentacoes(limite=200, conn=None):
    return fetch_all("""SELECT fm.id,fm.ocorrido_em,fm.tipo,fm.valor,fm.forma,cf.descricao,cf.tipo AS conta_tipo
        FROM financeiro_movimentacoes fm JOIN contas_financeiras cf ON cf.id=fm.conta_id
        ORDER BY fm.ocorrido_em DESC LIMIT %s""", (limite,), conn)


def criar_conta_compra(compra_id, descricao, total, vencimento, fornecedor_id, conn=None):
    return execute("""INSERT INTO contas_financeiras(tipo,origem,compra_id,descricao,contraparte,valor_original,vencimento)
        SELECT 'PAGAR','COMPRA',%s,%s,razao_social,%s,%s FROM fornecedores WHERE id=%s""",
        (compra_id,descricao,total,vencimento,fornecedor_id), conn)
    
def atualizar_status_tipo_compra(compra_id, status, conn=None):
    return execute("UPDATE contas_financeiras SET status=%s WHERE compra_id=%s", (status, compra_id), conn)

def atualizar_status_tipo_venda(venda_id, status, conn=None):
    return execute("UPDATE contas_financeiras SET status=%s WHERE venda_id=%s", (status, venda_id), conn)


def criar_conta_venda(venda_id, descricao, total, vencimento, cliente_id, conn=None):
    return execute("""INSERT INTO contas_financeiras(tipo,origem,venda_id,descricao,contraparte,valor_original,vencimento)
        SELECT 'RECEBER','VENDA',%s,%s,nome,%s,%s FROM clientes WHERE id=%s""",
        (venda_id,descricao,total,vencimento,cliente_id,), conn)
    
def cancelar_conta_venda(venda_id, conn=None):
    return execute("UPDATE conta_financeiras SET status=%s WHERE venda_id=%s", (venda_id, status_conta_financeira.StatusDaContaFinanceira.CANCELADA.name), conn)

def obter_para_liquidacao(conta_id, conn=None):
    return fetch_one("SELECT tipo,valor_original,valor_pago,status FROM contas_financeiras WHERE id=%s FOR UPDATE", (conta_id,), conn)

def inserir_movimentacao(conta_id, tipo, valor, forma, observacao, usuario_email, conn=None):
    return execute("INSERT INTO financeiro_movimentacoes(conta_id,tipo,valor,forma,observacao,usuario_email) VALUES (%s,%s,%s,%s,%s,%s)",
        (conta_id,tipo,valor,forma,observacao,usuario_email), conn)

def atualizar_liquidacao(conta_id, valor_pago, status, conn=None):
    return execute("UPDATE contas_financeiras SET valor_pago=%s,status=%s WHERE id=%s", (valor_pago,status,conta_id), conn)

def obter_por_compra_id(compra_id, conn=None):
     return fetch_one("SELECT tipo,valor_original,valor_pago,status FROM contas_financeiras WHERE compra_id=%s FOR UPDATE", (compra_id,), conn)
 
def obter_por_venda_id(venda_id, conn=None):
     return fetch_one("SELECT tipo,valor_original,valor_pago,status FROM contas_financeiras WHERE venda_id=%s FOR UPDATE", (venda_id,), conn)
 
def obter_por_conta_id(conta_id, conn=None):
    return fetch_one("SELECT id, origem, tipo,valor_original,valor_pago,status FROM contas_financeiras WHERE id=%s FOR UPDATE", (conta_id,), conn)
 
def cancelar_conta_manual(conta_id, conn=None):
    return execute("UPDATE contas_financeiras SET status='CANCELADA' WHERE id=%s", (conta_id,), conn)
 
def inserir_conta_manual(tipo, descricao, contraparte, valor_pago, valor_original, vencimento):
    return execute("""INSERT INTO contas_financeiras(tipo,origem,descricao,contraparte,valor_original,valor_pago,vencimento)VALUES (%s,'MANUAL',%s,%s,%s,%s,%s)""", (tipo, descricao, contraparte, valor_pago, valor_original, vencimento))
    
