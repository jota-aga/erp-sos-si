from repositories import estoque_repository

def listar_saldos():
    return estoque_repository.listar_saldos()

def listar_movimentacoes_estoque():
    return estoque_repository.listar_movimentacoes()