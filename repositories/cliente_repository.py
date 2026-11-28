from repositories.base_repository import fetch_all, fetch_one, execute


def listar(ativos=False, conn=None):
    return fetch_all("SELECT id, nome, tipo, documento, telefone, email, endereco, ativo FROM clientes ORDER BY nome", conn=conn)

def listar_ativos(conn=None):
    return fetch_all("SELECT id, nome, tipo, documento, telefone, email, endereco, ativo FROM clientes WHERE ativo=True ORDER BY nome", conn=conn)

def obter_ativo(cliente_id, conn=None):
    return fetch_one("SELECT id, nome FROM clientes WHERE id=%s AND ativo=TRUE", (cliente_id,), conn)


def inserir(nome, tipo, documento, telefone, email, endereco, ativo, conn=None):
    return execute("INSERT INTO clientes(nome,tipo,documento,telefone,email,endereco,ativo) VALUES (%s,%s,%s,%s,%s,%s,%s)",
        (nome, tipo, documento, telefone, email, endereco, ativo), conn)
    
def atualizar(client_id, nome, tipo, documento, telefone, email, endereco, ativo, conn=None):
    return execute("""
                   UPDATE clientes
                   SET nome = %s,
                    tipo = %s,
                    documento = %s,
                    telefone = %s,
                    email = %s,
                    endereco = %s,
                    ativo = %s
                   WHERE id=%s
                   """,
        (nome, tipo, documento, telefone, email, endereco, ativo, client_id), conn)
    
def deletar(cliente_id, conn=None):
    return execute("DELETE FROM clientes WHERE id=%s",
        (cliente_id,), conn)
    
def obter_por_documento(documento, conn=None):
    return fetch_one("""SELECT id, nome, tipo, documento, telefone, email, endereco, ativo 
                     FROM clientes 
                     WHERE documento=%s""", (documento,), conn=conn)
