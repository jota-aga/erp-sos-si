from repositories.base_repository import fetch_all, fetch_one, execute
from enums import status_conta_financeira

def listar_movimentacoes(limite=200, conn=None):
    return fetch_all("""SELECT fm.id,fm.ocorrido_em,fm.tipo,fm.valor,fm.forma,cf.descricao,cf.tipo AS conta_tipo
        FROM financeiro_movimentacoes fm JOIN contas_financeiras cf ON cf.id=fm.conta_id
        ORDER BY fm.ocorrido_em DESC LIMIT %s""", (limite,), conn)

def inserir_movimentacao(conta_id, tipo, valor, forma, observacao, usuario_email, conn=None):
    return execute("INSERT INTO financeiro_movimentacoes(conta_id,tipo,valor,forma,observacao,usuario_email) VALUES (%s,%s,%s,%s,%s,%s)",
        (conta_id,tipo,valor,forma,observacao,usuario_email), conn)