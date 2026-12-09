from repositories.base_repository import fetch_all, fetch_one, execute

def obter_por_email(email, conn=None):
    return fetch_one("SELECT nome, email, ativo FROM usuarios WHERE email=%s", (email,), conn)
