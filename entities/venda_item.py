from dataclasses import dataclass
from decimal import Decimal
@dataclass
class VendaItem:
    id: int
    venda_id: int
    produto_id: int
    quantidade: int
    preco_unitario: Decimal
    custo_unitario: Decimal
    subtotal: Decimal