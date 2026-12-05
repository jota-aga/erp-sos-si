from dataclasses import dataclass
from enums.tipo_cliente import TipoCliente

@dataclass
class Cliente:
    id: int
    nome: str
    tipo: TipoCliente
    documento: str
    telefone: str
    email: str
    endereco: str
    ativo: bool
    criado_em: str