from repositories import categoria_repository

def salvar_categoria(
    dados: dict,
    categoria_id: int | None = None,
):
    validar_dados(dados)
    validar_nome_repetido(categoria_id, dados["nome"])
    
    
    if(categoria_id):
        categoria_repository.atualizar(categoria_id, **dados)
    else:
        categoria_repository.inserir(**dados)
        
def listar_categorias():
    return categoria_repository.listar()

def listar_categorias_ativas():
    return categoria_repository.listar_ativas()

def deletar_categoria(categoria_id):
    if(categoria_id == None):
        raise ValueError("Id da categoria está vazia")
    try:
        categoria_repository.deletar(categoria_id)
    except Exception as e:
        raise ValueError("Categoria não existe ou ela está sendo referenciada em outra tabela")
            
def validar_dados(dados:dict):
    if (dados["nome"] == None or not dados["nome"].strip()):
            raise ValueError("Nome é obrigatório.")
        
def validar_nome_repetido(id, nome):
    if(nome):
        categoria_repetida = categoria_repository.obter_por_nome(nome)
        if(categoria_repetida and categoria_repetida["id"] != id):
            raise ValueError("Categoria com esse nome já existe")