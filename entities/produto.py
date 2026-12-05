from dataclasses import dataclass
from decimal import Decimal
from enums.tipo_unidade import TipoUnidade
class Produto: 
    id: int
    nome: str
    categoria_id: int
    unidade: TipoUnidade
    volume_ml: int
    custo_referencia: Decimal
    preco_venda: Decimal
    estoque_minimo: int
    ativo: bool
    criado_em: str
    
    