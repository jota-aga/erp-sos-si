import streamlit as st
from utils import auth


st.set_page_config(page_title="SOS ERP", page_icon="📦", layout="wide")

auth.exibir_tela_login()

usuario = auth.get_usuario()
    
st.title("ERP | SOS", text_alignment="center")
st.markdown(f"""
    Bem-vindo, {usuario['nome']} 

    Aqui você consegue gerenciar tudo em um só lugar! 
    """
    ,text_alignment="center")

