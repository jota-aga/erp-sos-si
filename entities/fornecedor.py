from dataclasses import dataclass

@dataclass
class Fornecedor:
    id: int = None
    razao_social: str = ""
    nome_fantasia: str = ""
    documento: str = ""
    telefone: str = ""
    email: str = ""
    ativo: bool = None
    criado_em: str = ""
    