from repositories import fornecedor_repository
            
def salvar_fornecedor(
    dados: dict,
    fornecedor_id: int | None = None,
):
                
    validar_dados(dados)
    validar_documento_repetido(fornecedor_id, dados["documento"])
    
    if(fornecedor_id):
        fornecedor_repository.atualizar(fornecedor_id, **dados)
    else:
        fornecedor_repository.inserir(**dados)
        
    
def listar_fornecedores():
    return fornecedor_repository.listar()

def listar_fornecedores_ativos():
    return fornecedor_repository.listar_ativos()

def deletar_fornecedor(fornecedor_id):
    if(fornecedor_id == None):
        raise ValueError("Id do fornecedor está vazio")
    try:
        fornecedor_repository.deletar(fornecedor_id)
    except Exception as e:
        raise ValueError("Fornecedor não existe ou ele está sendo referenciado em outra tabela")
            
def validar_dados(dados:dict):
    if not dados["razao_social"].strip():
            raise ValueError("Razão Social é obrigatório.")
        
def validar_documento_repetido(id, documento=None):
    if(documento):
        fonecedor_repetido = fornecedor_repository.obter_por_documento(documento)
        if(fonecedor_repetido and id != fonecedor_repetido["id"]):
            raise ValueError("Fornecedor com esse documento já existe")
        