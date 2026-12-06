
from repositories import produto_repository
from enums.modo_formulario import ModoFormulario


def salvar_produto(produto):
    validar_produto(produto)
    validar_sku_repetido(produto)

    if produto.id == None:
        produto_repository.inserir(produto.sku.strip(), produto.nome.strip(), produto.categoria_id, produto.unidade, produto.volume_ml,produto.custo_referencia,produto.preco_venda, produto.estoque_minimo, produto.ativo)

    else:
        produto_repository.atualizar(produto.id, produto.sku.strip(), produto.nome.strip(), produto.categoria_id, produto.unidade, produto.volume_ml,produto.custo_referencia,produto.preco_venda, produto.estoque_minimo, produto.ativo)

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

def validar_produto(produto):
    if (produto.sku == None or not produto.sku.strip()):
        raise ValueError("SKU é obrigatório.")

    if (produto.nome == None or not produto.nome.strip()):
        raise ValueError("Nome é obrigatório.")

    if produto.preco_venda <= 0:
        raise ValueError("Preço de venda deve ser maior que zero.")
    
    if produto.volume_ml <= 0:
            raise ValueError("Volume deve ser maior que zero.")
    
    if produto.custo_referencia <= 0:
                raise ValueError("Custo referência deve ser maior que zero.")
            
    if produto.estoque_minimo <= 0:
                    raise ValueError("Estoque mínimo deve ser maior que zero.")
    
def validar_sku_repetido(produto):
    produto_repetido = produto_repository.obter_por_sku(produto.sku.strip())
    
    if(produto_repetido and produto_repetido["id"] != produto.id):
        raise ValueError("Já existe produto cadastrado com esse SKU")
