import streamlit as st

def exibir_mensagem(alvo):
    if "mensagem" in st.session_state and st.session_state["mensagem"]["alvo"] == alvo:
        tipo = st.session_state["mensagem"]["tipo"]
        texto = st.session_state["mensagem"]["texto"]

        if tipo == "sucesso":
            st.success(texto)
        elif tipo == "erro":
            st.error(texto)
        elif tipo == "cuidado":
            st.warning(texto)
        elif tipo == "info":
            st.info(texto)
        
        del st.session_state["mensagem"]


def definir_mensagem(tipo, alvo, texto):
    st.session_state["mensagem"] = {
        "tipo": tipo,
        "alvo": alvo,
        "texto": texto
    }