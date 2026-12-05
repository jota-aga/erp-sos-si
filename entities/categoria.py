from dataclasses import dataclass

@dataclass
class Categoria:
    id: int = None
    nome: str = ""
    descricao: str = None
    ativo: bool = None