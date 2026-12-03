import streamlit as st
from utils import auth


st.set_page_config(page_title="SOS ERP", page_icon="📦", layout="wide")

auth.exibir_autenticacao()

usuario = auth.get_usuario()
    
st.title("ERP | SOS")
st.markdown(f"""
    Bem-vindo, {usuario['nome']} 

    Aqui você consegue gerenciar tudo em um só lugar! 
    """)

