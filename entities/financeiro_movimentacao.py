from dataclasses import dataclass
from enums.tipo_movimentacao_financeira import TipoMovimentacaoFinanceira
from enums.origem_conta_financeira import OrigemContaFinanceira
from enums.forma_pagamento import FormaPagamento
from decimal import Decimal
from datetime import datetime, date

@dataclass
class MovimentacaoFinanceira:
    id: int
    conta_id: int
    tipo: TipoMovimentacaoFinanceira
    valor: Decimal
    forma: FormaPagamento
    observacao: str
    ocorrido_em: datetime
    usuario_email: str