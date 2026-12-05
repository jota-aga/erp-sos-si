from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from enums.movimentacao_status import MovimentacaoStatus
@dataclass
class Venda:
    id: int
    cliente_id: int
    status: MovimentacaoStatus
    data_venda: datetime
    observacao: str
    total: Decimal
    criado_por: str
    criado_em: datetime