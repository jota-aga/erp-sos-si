from repositories import cliente_repository
            
def salvar_cliente(
    dados: dict,
    cliente_id: int | None = None,
):
    validar_documento_repetido(cliente_id, dados["documento"])
    validar_dados(dados)
    
    if(cliente_id):
        cliente_repository.atualizar(cliente_id, **dados)
    else:
        cliente_repository.inserir(**dados)
        
def listar_clientes():
    return cliente_repository.listar()

def listar_clientes_ativos():
    return cliente_repository.listar_ativos()

def deletar_cliente(cleinte_id):
    if(cleinte_id == None):
        raise ValueError("Id do cliente está vazio")
    try:
        cliente_repository.deletar(cleinte_id)
    except Exception as e:
        raise ValueError("Cliente não existe ou ele está sendo referenciado em outra tabela")
            
def validar_dados(dados:dict):
    if not dados["nome"].strip():
            raise ValueError("Nome é obrigatório.")
        
def validar_documento_repetido(id, documento):
    if(documento):
        cliente_repetido = cliente_repository.obter_por_documento(documento)
        if(cliente_repetido and cliente_repetido["id"] != id):
            raise ValueError("Cliente com esse documento já existe")