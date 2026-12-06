from dataclasses import dataclass
from decimal import Decimal
@dataclass
class CompraItem:
    id: int = None
    compra_id: int = None
    produto_id: int = None
    quantidade: int = None
    custo_unitario: Decimal = None
    subtotal: Decimal = None