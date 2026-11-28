import streamlit as st

def is_usuario_logado():
    is_logged = False
    
    try:
        is_logged = st.user.is_logged_in
    except (KeyError, AttributeError, TypeError):
        is_logged = False
    
    return is_logged

def logout_button():
    return st.button("Logout", on_click=st.logout)

def exibir_tela_login():
    if(is_usuario_logado() == False):
        st.title("Distribuidora ERP")
        st.write("Entre com sua conta Google para acessar o sistema.")
                        
        st.button("Entrar com Google", on_click=st.login, args=("google",), type="primary")
        st.stop()
    else:
        logout_button()

        

def get_usuario():
    email = getattr(st.user, "email", None)
    nome = getattr(st.user, "name", None) or email or "Usuário"
    
    return {"email": email, "nome": nome}

       