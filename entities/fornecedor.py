from dataclasses import dataclass

@dataclass
class Fornecedor:
    id: int
    razao_social: str
    nome_fantasia: str
    documento: str
    telefone: str
    email: str
    ativo: bool
    criado_em: str
    