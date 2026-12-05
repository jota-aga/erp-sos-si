from repositories import cliente_repository
            
def salvar_cliente(cliente):
    validar_documento_repetido(cliente)
    validar_dados(cliente)
    
    if(cliente.id):
        cliente_repository.atualizar(cliente.id, cliente.nome.strip(), cliente.tipo, cliente.documento.strip(), cliente.telefone.strip(), cliente.email.strip(), cliente.endereco.strip(), cliente.ativo)
    else:
        cliente_repository.inserir(cliente.nome, cliente.tipo, cliente.documento, cliente.telefone, cliente.email, cliente.endereco, cliente.ativo)
        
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
            
def validar_dados(cliente):
    if not cliente.nome.strip():
            raise ValueError("Nome é obrigatório.")
        
def validar_documento_repetido(cliente):
    if(cliente.documento):
        cliente_repetido = cliente_repository.obter_por_documento(cliente.documento.strip())
        if(cliente_repetido and cliente_repetido["id"] != cliente.id):
            raise ValueError("Cliente com esse documento já existe")