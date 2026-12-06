from dataclasses import dataclass
from enums.tipo_conta_financeira import TipoContaFinanceira
from enums.origem_conta_financeira import OrigemContaFinanceira
from enums.status_conta_financeira import StatusDaContaFinanceira
from decimal import Decimal
from datetime import datetime, date

@dataclass
class ContaFinanceira:
    id: int = None
    tipo: TipoContaFinanceira = None
    origem: OrigemContaFinanceira = None
    compra_id: int = None
    venda_id: int = None
    descricao: str = ""
    contraparte:str = ""
    valor_original: Decimal = None
    valor_pago: Decimal = None
    vencimento: date = None
    status: StatusDaContaFinanceira = None
    criado_em: datetime = None