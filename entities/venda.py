from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from enums.movimentacao_status import MovimentacaoStatus
@dataclass
class Venda:
    id: int = None
    cliente_id: int = None
    status: MovimentacaoStatus = None
    data_venda: datetime = None
    observacao: str = ""
    total: Decimal = None
    criado_por: str = ""
    criado_em: datetime = None