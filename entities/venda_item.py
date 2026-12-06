from dataclasses import dataclass
from decimal import Decimal
@dataclass
class VendaItem:
    id: int = None
    venda_id: int = None
    produto_id: int = None
    quantidade: int = None
    preco_unitario: Decimal = None
    custo_unitario: Decimal = None
    subtotal: Decimal = None