from repositories.base_repository import fetch_all, fetch_one, execute

def inserir(nome, descricao, ativo, conn=None):
    return execute("INSERT into categorias (nome, descricao, ativo) VALUES(%s, %s, %s)", (nome, descricao, ativo), conn=conn)

def atualizar(id, nome, descricao, ativo, conn=None):
    return execute("UPDATE categorias SET nome=%s, descricao=%s, ativo=%s WHERE id=%s", (nome, descricao, ativo, id), conn=conn)

def listar(conn=None):
    return fetch_all("SELECT id, nome, descricao, ativo FROM categorias ORDER BY nome", conn=conn)

def listar_ativas(conn=None):
    return fetch_all("SELECT id, nome FROM categorias WHERE ativo=True ORDER BY nome", conn=conn)

def obter_por_nome(nome, conn=None):
    return fetch_one("SELECT id, nome FROM categorias WHERE nome=%s ORDER BY nome", (nome,), conn=conn)

def deletar(id, conn=None):
    return execute("DELETE FROM categorias WHERE id=%s", (id,), conn=conn)
