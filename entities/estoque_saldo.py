from dataclasses import dataclass
from datetime import datetime
@dataclass
class EstoqueSaldo:
    produto_id: int
    quantidade: int
    atualizado_em: datetime
    
