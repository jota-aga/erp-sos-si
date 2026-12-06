from dataclasses import dataclass
from decimal import Decimal
from enums.movimentacao_status import MovimentacaoStatus
from datetime import datetime, date

@dataclass
class Compra:
    id: int = None
    fornecedor_id: int = None
    numero_documento: str = ""
    status: MovimentacaoStatus = None
    data_compra: date = None
    observacao: str = None
    total: Decimal = None
    criado_por: str = ""
    criado_em: datetime = None