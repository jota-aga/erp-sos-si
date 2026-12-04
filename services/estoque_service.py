from repositories import produto_repository, estoque_movimentacao_repository

def listar_saldos():
    return produto_repository.listar_saldos()

def listar_movimentacoes_estoque():
    return estoque_movimentacao_repository.listar_movimentacoes()