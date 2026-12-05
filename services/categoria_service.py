from repositories import categoria_repository
from entities.categoria import Categoria
def salvar_categoria(
    categoria: Categoria,
):
    validar_dados(categoria)
    validar_nome_repetido(categoria)
    
    
    if(categoria.id):
        categoria_repository.atualizar(categoria.id, categoria.nome.strip(), categoria.descricao.strip(), categoria.ativo)
    else:
        categoria_repository.inserir(categoria.nome.strip(), categoria.descricao.strip(), categoria.ativo)
        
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
            
def validar_dados(categoria):
    if (categoria.nome == None or not categoria.nome.strip()):
            raise ValueError("Nome é obrigatório.")
        
def validar_nome_repetido(categoria):
    categoria_repetida = categoria_repository.obter_por_nome(categoria.nome.strip())
    if(categoria_repetida and categoria_repetida["id"] != categoria.id):
        raise ValueError("Categoria com esse nome já existe")