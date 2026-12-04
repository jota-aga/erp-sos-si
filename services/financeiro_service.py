from decimal import Decimal
from db.connection import transaction
from repositories import conta_financeira_repository, financeiro_repository
from enums.movimentacao_status import MovimentacaoStatus
from enums.tipo_movimentacao_financeira import TipoMovimentacaoFinanceira
from enums.tipo_conta_financeira import TipoContaFinanceira
from enums.status_conta_financeira import StatusDaContaFinanceira
from enums.origem_conta_financeira import OrigemContaFinanceira

def registrar_movimentacao_financeira(conta_id, valor, forma, usuario_email=None, observacao=None):
    valor = Decimal(str(valor))
    if valor <= 0:
        raise ValueError("O valor deve ser maior que zero.")
    
    with transaction() as conn:
        with conn.cursor() as cur:
            
            conta = conta_financeira_repository.obter_para_liquidacao(conta_id, conn)
            
            if not conta or conta['status'] == MovimentacaoStatus.CANCELADA.name:
                raise ValueError("Conta não encontrada ou cancelada.")
            
            tipo = conta['tipo']
            valor_original = conta['valor_original']
            valor_pago = conta['valor_pago']
            status = conta['status']

            saldo = Decimal(str(valor_original)) - Decimal(str(valor_pago))

            if valor > saldo:
                raise ValueError(f"Valor superior ao saldo da conta ({saldo}).")
            
            if tipo == TipoContaFinanceira.PAGAR.name:
                evento = TipoMovimentacaoFinanceira.PAGAMENTO.name  
            else:
                evento = TipoMovimentacaoFinanceira.RECEBIMENTO.name

            financeiro_repository.inserir_movimentacao(conta_id, evento, valor, forma, observacao, usuario_email,conn)
            
            novo_pago = Decimal(str(valor_pago)) + valor
            novo_status = StatusDaContaFinanceira.PAGA.name if novo_pago == Decimal(str(valor_original)) else StatusDaContaFinanceira.PARCIAL.name
            conta_financeira_repository.atualizar_liquidacao(conta_id, novo_pago, novo_status, conn)

def registrar_conta_manual(tipo_conta, descricao, vencimento, valor_original, valor_pago,contraparte):
    conta_financeira_repository.inserir_conta_manual(tipo_conta, descricao, contraparte, valor_original, valor_pago, vencimento)
    
def cancelar_conta_manual(conta_id):
    conta = conta_financeira_repository.obter_por_conta_id(conta_id)
    
    if(not conta):
        raise ValueError("Conta não encontrada")
    
    if(conta["origem"] != OrigemContaFinanceira.MANUAL.name or conta["status"] != StatusDaContaFinanceira.ABERTA.name):
        raise ValueError("""Não foi possível cancelar a conta. Para cancelar ela deve ser de origem manual e deve estar em aberto.
                         Para cancelar conta de origem compra ou venda, vá para seus respectivos módulos.""")
    
    conta_financeira_repository.cancelar_conta_manual(conta_id)
    
def listar_movimentacoes_financeira():
    return financeiro_repository.listar_movimentacoes()