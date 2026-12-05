import streamlit as st
import pandas as pd
from utils import auth
from enums.modo_formulario import ModoFormulario
from services import  categoria_service
from utils import mensagens
import traceback
from entities.categoria import Categoria

categoria = None
categoria_selecionada = st.session_state.get("categoria_edicao")
modo_formulario = ModoFormulario.CADASTRAR

def iniciar_nova_categoria():
    categoria = Categoria()
    categoria.nome = ""
    categoria.descricao = ""
    categoria.ativo = True
    
    return categoria
    
def iniciar_edicao_categoria():
    categoria = Categoria()
    categoria.id = categoria_selecionada["id"]
    categoria.nome = categoria_selecionada["nome"]
    categoria.descricao = categoria_selecionada["descricao"]
    categoria.ativo = categoria_selecionada["ativo"]
    
    return categoria

st.set_page_config(page_title="Cadastros | Distribuidora ERP", layout="wide")

auth.exibir_autenticacao()

st.title("Categorias")

st.subheader("Formulário Categorias")

if st.button("Nova Categorias"):
    st.session_state["categoria_edicao"] = None
    st.rerun()
    
if(categoria_selecionada):
    modo_formulario = ModoFormulario.EDITAR
    categoria = iniciar_edicao_categoria()
    
else:
    modo_formulario = ModoFormulario.CADASTRAR 
    categoria = iniciar_nova_categoria() 

categorias = categoria_service.listar_categorias()

with st.form("categoria_form", clear_on_submit=True):
    mensagens.exibir_mensagem("formulario")
    

    a, b = st.columns(2)

    categoria.nome = a.text_input(
        "Nome da categoria *",
        value=categoria.nome
    )
    
    if(modo_formulario == ModoFormulario.EDITAR):
        opcoes_ativo = [True, False]
        categoria.ativo = b.selectbox("Ativo",
                    options=opcoes_ativo,
                    index= opcoes_ativo.index(categoria.ativo))
        
    categoria.descricao = a.text_area(
        "Descrição da categoria",
        value=categoria.descricao
    )

    
    ok = st.form_submit_button(modo_formulario.value + " categoria")
    
    if ok:
        try:            
            categoria_service.salvar_categoria(categoria)
            
            if modo_formulario == ModoFormulario.CADASTRAR:
                mensagens.definir_mensagem("sucesso", "formulario", "Categoria cadastrada com sucesso!")
                
            elif modo_formulario == ModoFormulario.EDITAR:
                st.session_state["categoria_edicao"] = None
                modo_formulario = ModoFormulario.CADASTRAR
                mensagens.definir_mensagem("sucesso", "formulario", "Categoria editada com sucesso!")
                
            st.rerun()
            
        except Exception as e: 
            mensagens.definir_mensagem("erro", "formulario", str(e))
            traceback.print_exc()
            st.rerun()

mensagens.exibir_mensagem("tabela")
    
st.subheader("Categorias cadastradas")
try: 
    df = pd.DataFrame(categorias)
    selecao = st.dataframe(df, width="stretch", hide_index=True, on_select="rerun", selection_mode="single-row")

except Exception as e: 
    mensagens.definir_mensagem("erro","tabela", "Erro ao carregar tabela: "+ str(e))

btn_editar_categoria = st.button("Editar categoria selecionada") 

if btn_editar_categoria:
    if selecao.selection.rows:
        indice = selecao.selection.rows[0]

        st.session_state["categoria_edicao"] = categorias[indice]
        modo_formulario = ModoFormulario.EDITAR
    else:
        mensagens.definir_mensagem("cuidado", "tabela", "Selecione uma categoria na tabela")
        
    st.rerun()
            
if st.button("Excluir categoria selecionada"):
    if selecao.selection.rows:
        indice = selecao.selection.rows[0]
        categoria_id = categorias[indice]["id"]
        try:
            categoria_service.deletar_categoria(categoria_id)
            mensagens.definir_mensagem("sucesso", "tabela",  "Categoria deletada com sucesso!")
        except Exception as e: 
            mensagens.definir_mensagem("erro", "tabela",  "Não foi possível deletar a categoria: " + str(e))
    else:
        mensagens.definir_mensagem("cuidado","tabela",  "Selecione uma categoria na tabela")
        
    st.rerun()
