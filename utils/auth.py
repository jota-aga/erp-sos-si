import streamlit as st
from repositories import usuario_repository  

def is_usuario_logado():
    is_logged = False
    
    try:
        is_logged = st.user.is_logged_in
    except (KeyError, AttributeError, TypeError):
        is_logged = False
    
    return is_logged

def validar_email_logado():
    email_usuario_logado = getattr(st.user, "email", None)
    usuario = usuario_repository.obter_por_email(email_usuario_logado)
    if(not usuario):
        st.logout()
        st.stop()

def exibir_autenticacao():
    if(is_usuario_logado() == False):
        st.title("Distribuidora ERP")
        st.write("Entre com sua conta Google para acessar o sistema.")
        st.button("Entrar com Google", on_click=st.login, args=("google",), type="primary", )
        st.stop()
        
    validar_email_logado()
    
    if st.button("Logout"):
        st.logout()      

def get_usuario():
    email = getattr(st.user, "email", None)
    nome = getattr(st.user, "name", None) or email or "Usuário"
    
    return {"email": email, "nome": nome}

       