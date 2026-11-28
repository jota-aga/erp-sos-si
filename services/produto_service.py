
from repositories import produto_repository
from enums.modo_formulario import ModoFormulario


def salvar_produto(
    dados: dict,
    produto_id: int | None = None,
):
    validar_produto(dados)
    validar_sku_repetido(produto_id, dados["sku"])

    if produto_id == None:
        produto_repository.inserir(**dados)

    else:
        produto_repository.atualizar(produto_id, **dados)

def deletar_produto(produto_id):
    if produto_id == None:
        raise ValueError("Id do produto está vazio")
    try:
        produto_repository.deletar(produto_id)
    except Exception as e:
        raise ValueError("Produto não existe ou ele está sendo referenciado em outra tabela")
    
def listar_produtos():
    return produto_repository.listar()

def listar_produtos_ativos():
    return produto_repository.listar_ativos()

def validar_produto(dados: dict):
    if (dados["sku"] == None or not dados["sku"].strip()):
        raise ValueError("SKU é obrigatório.")

    if (dados["nome"] == None or not dados["nome"].strip()):
        raise ValueError("Nome é obrigatório.")

    if dados["preco_venda"] <= 0:
        raise ValueError("Preço de venda deve ser maior que zero.")
    
def validar_sku_repetido(id, sku):
    produto_repetido = produto_repository.obter_por_sku(sku)
    
    if(produto_repetido and produto_repetido["id"] != id):
        raise ValueError("Já existe produto cadastrado com esse SKU")
