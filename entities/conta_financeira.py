from dataclasses import dataclass
from enums.tipo_conta_financeira import TipoContaFinanceira
from enums.origem_conta_financeira import OrigemContaFinanceira
from enums.status_conta_financeira import StatusDaContaFinanceira
from decimal import Decimal
from datetime import datetime, date

@dataclass
class ContaFinanceira:
    id: int
    tipo: TipoContaFinanceira
    origem: OrigemContaFinanceira
    compra_id: int
    venda_id: int
    descricao: str
    contraparte:str
    valor_original: Decimal
    valor_pago: Decimal
    vencimento: date
    status: StatusDaContaFinanceira
    criado_em: datetime