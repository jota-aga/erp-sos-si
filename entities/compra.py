from dataclasses import dataclass
from decimal import Decimal
from enums.movimentacao_status import MovimentacaoStatus
from datetime import datetime
class Compra:
    id: int
    fornecedor_id: int
    numero_documento: str
    status: MovimentacaoStatus
    data_compra: str
    observacao: str
    total: Decimal
    criado_por: str
    criado_em: datetime