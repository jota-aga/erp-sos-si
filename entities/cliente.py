from dataclasses import dataclass
from enums.tipo_cliente import TipoCliente

@dataclass
class Cliente:
    id: int = None
    nome: str = ""
    tipo: TipoCliente = ""
    documento: str = ""
    telefone: str = ""
    email: str = ""
    endereco: str = ""
    ativo: bool = None
    criado_em: str = ""