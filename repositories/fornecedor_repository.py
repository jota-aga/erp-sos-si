from repositories.base_repository import fetch_all, fetch_one, execute

def listar(conn=None):
    return fetch_all("SELECT id, razao_social, nome_fantasia, documento, telefone, email, ativo FROM fornecedores ORDER BY razao_social", conn=conn)

def listar_ativos(conn=None):
    return fetch_all("""
                     SELECT id, razao_social, nome_fantasia, documento, telefone, email, ativo 
                     FROM fornecedores 
                     WHERE ATIVO = True
                     ORDER BY razao_social
                     """, conn=conn)


def obter_ativo(fornecedor_id, conn=None):
    return fetch_one("SELECT id, razao_social FROM fornecedores WHERE id=%s AND ativo=TRUE", (fornecedor_id,), conn)

def deletar(fornecedor_id, conn=None):
    return execute("DELETE FROM fornecedores WHERE id=%s", (fornecedor_id,), conn)

def inserir(razao_social, nome_fantasia, documento, telefone, email, ativo, conn=None):
    return execute("INSERT INTO fornecedores(razao_social,nome_fantasia,documento,telefone,email,ativo) VALUES (%s,%s,%s,%s,%s,%s)",
        (razao_social, nome_fantasia , documento , telefone , email , ativo), conn)
    
def atualizar(fornecedor_id, razao_social, nome_fantasia, documento, telefone, email, ativo, conn=None):

    return execute("""
                UPDATE fornecedores
                SET razao_social = %s,
                    nome_fantasia = %s,
                    documento = %s,
                    telefone = %s,
                    email = %s,
                    ativo = %s
                WHERE id = %s
            """, (razao_social, nome_fantasia, documento, telefone, email, ativo, fornecedor_id,
            ), conn)
    
def obter_por_documento(documento, conn=None):
    return fetch_one("""SELECT id, razao_social, nome_fantasia, documento, telefone, email, ativo FROM fornecedores WHERE         documento=%s""", (documento,), conn)
