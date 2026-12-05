from dataclasses import dataclass
from enums.tipo_movimentacao_estoque import TipoMovimentacaoNoEstoque
from decimal import Decimal
from datetime import datetime
@dataclass
class EstoqueMovimentacao:
    id: int
    produto_id: int
    tipo: TipoMovimentacaoNoEstoque
    quantidade: int
    saldo_apos: Decimal
    compra_id: int
    venda_id: int
    observacao: str
    ocorrido_em: datetime
    usuario_email: str