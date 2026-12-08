from repositories import conta_financeira_repository

def listar_contas_por_tipo(tipo):
    return conta_financeira_repository.listar_contas(tipo)
