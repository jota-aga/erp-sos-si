from repositories import fornecedor_repository
from utils.validador_documento import validar_cnpj
            
def salvar_fornecedor(fornecedor):
                
    validar_dados(fornecedor)
    validar_documento_repetido(fornecedor)
    
    if(fornecedor.id):
        fornecedor_repository.atualizar(fornecedor.id, fornecedor.razao_social.strip(), fornecedor.nome_fantasia.strip(), fornecedor.documento.strip(), fornecedor.telefone.strip(), fornecedor.email.strip(), fornecedor.ativo)
    else:
        fornecedor_repository.inserir(fornecedor.razao_social.strip(), fornecedor.nome_fantasia.strip(), fornecedor.documento.strip(), fornecedor.telefone.strip(), fornecedor.email.strip(), fornecedor.ativo)
        
    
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
            
def validar_dados(fornecedor):
    if not fornecedor.razao_social.strip():
            raise ValueError("Razão Social é obrigatório.")
    if not fornecedor.documento:
        raise ValueError("CNPJ é obrigatório.")
    if not validar_cnpj(fornecedor.documento):
        raise ValueError("CNPJ inválido.")
        
def validar_documento_repetido(fornecedor):
    if(fornecedor.documento):
        fonecedor_repetido = fornecedor_repository.obter_por_documento(fornecedor.documento.strip())
        if(fonecedor_repetido and fornecedor.id != fonecedor_repetido["id"]):
            raise ValueError("Fornecedor com esse documento já existe")
        