from enum import Enum
class TipoMovimentacaoFinanceira(Enum):
    PAGAMENTO = "Pagamento"
    RECEBIMENTO = "Recebimento"
    ESTORNO = "Estorno"