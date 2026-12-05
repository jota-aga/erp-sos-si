from dataclasses import dataclass
from decimal import Decimal
@dataclass
class CompraItem:
    id: int
    compra_id: int
    venda_id: int
    quantidade: int
    custo_unitario: Decimal
    subtotal: Decimal