from dataclasses import dataclass
from decimal import Decimal
from enums.tipo_unidade import TipoUnidade
@dataclass
class Produto: 
    id: int = None
    sku: str = ""
    nome: str = ""
    categoria_id: int = None
    unidade: TipoUnidade = None
    volume_ml: int = None
    custo_referencia: Decimal = None
    preco_venda: Decimal = None
    estoque_minimo: Decimal = None
    ativo: bool = None
    criado_em: str = ""
    
    