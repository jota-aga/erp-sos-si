import streamlit as st
import pandas as pd
from utils import auth
from enums.tipo_unidade import TipoUnidade
from enums.modo_formulario import ModoFormulario
from services import produto_service, categoria_service
from utils import mensagens
from entities.produto import Produto
from decimal import Decimal
import traceback

auth.exibir_autenticacao()
produto = None
categoria = None
produto_selecionado = st.session_state.get("produto_edicao")
categorias = categoria_service.listar_categorias_ativas()
produtos = produto_service.listar_produtos()
modo_formulario = ModoFormulario.CADASTRAR

def iniciar_novo_produto():
    produto = Produto()
    produto.ativo = True
    produto.volume_ml = 0
    produto.custo_referencia = Decimal(0.0)
    produto.preco_venda = Decimal(0.0)
    produto.estoque_minimo = Decimal(0.0)
    
    return produto
    
def iniciar_edicao_produto():
    produto = Produto()
    produto.id = produto_selecionado["id"]
    produto.sku = produto_selecionado["sku"]
    produto.nome = produto_selecionado["nome"]
    produto.categoria_id = produto_selecionado["categoria_id"]
    produto.unidade = produto_selecionado["unidade"]
    produto.volume_ml = produto_selecionado["volume_ml"]
    produto.custo_referencia = produto_selecionado["custo_referencia"]
    produto.preco_venda = produto_selecionado["preco_venda"]
    produto.estoque_minimo = produto_selecionado["estoque_minimo"]
    produto.ativo = produto_selecionado["ativo"]
    
    return produto
    
if(produto_selecionado):
    modo_formulario = ModoFormulario.EDITAR
    produto = iniciar_edicao_produto()
    for c in categorias:
        if(c["id"] == produto.categoria_id):
            categoria = c
else:
    modo_formulario = ModoFormulario.CADASTRAR
    produto = iniciar_novo_produto()

st.set_page_config(page_title="Cadastros | Distribuidora ERP", layout="wide")

st.title("Produtos")

st.subheader("Formulário Produto")

if modo_formulario == ModoFormulario.EDITAR:
    btn_novo_produto = st.button("Novo Produto")
    if btn_novo_produto:
        st.session_state["produto_edicao"] = None
        st.rerun()

with st.form("produto_form", clear_on_submit=True):
    mensagens.exibir_mensagem("formulario")

    unidades = [u.name for u in TipoUnidade]

    a, b = st.columns(2)
        
    produto.sku = a.text_input(
        "SKU / código *",
        value=produto.sku
    )

    produto.nome = b.text_input(
        "Nome do produto *",
        value=produto.nome
    )

    categoria = st.selectbox(
        "Categoria",
        options=[None] + categorias,
        index= categorias.index(categoria)+1 if categoria else 0,
        format_func=lambda x: "Sem categoria" if x is None else x["nome"]
    )

    a, b, c, d = st.columns(4)

    produto.unidade = a.selectbox(
        "Unidade",
        options=unidades
    )

    produto.volume_ml = b.number_input(
        "Volume (ml)",
        min_value=0,
        step=100,
        value=produto.volume_ml
    )

    produto.custo_referencia = Decimal(str(c.number_input(
        "Custo de referência (R$)",
        min_value=0.0,
        step=0.5,
        value=float(produto.custo_referencia)
    )))

    produto.preco_venda = Decimal(str(d.number_input(
        "Preço de venda (R$)",
        min_value=0.0,
        step=0.5,
        value=float(produto.preco_venda)
    )))
    
    a,b = st.columns(2)

    produto.estoque_minimo = Decimal(str(a.number_input(
        "Estoque mínimo",
        min_value=0.0,
        step=1.0,
        value=float(produto.estoque_minimo)
    )))
    
    if(modo_formulario == ModoFormulario.EDITAR):
        opcoes_ativo = [True, False]
        produto.ativo = b.selectbox("Ativo",
                    index= opcoes_ativo.index(produto.ativo),
                    options=opcoes_ativo)

    
    ok = st.form_submit_button(modo_formulario.value + " Produto")
    
    if ok:
        try:
            produto.categoria_id = categoria["id"] if categoria else None
            produto_service.salvar_produto(produto)
            
            if modo_formulario == ModoFormulario.CADASTRAR:
                mensagens.definir_mensagem("sucesso", "formulario", "Produto cadastrado com sucesso!")
                
            elif modo_formulario == ModoFormulario.EDITAR:
                st.session_state["produto_edicao"] = None
                modo_formulario = ModoFormulario.CADASTRAR
                mensagens.definir_mensagem("sucesso", "formulario", "Produto editado com sucesso!")
                
            st.rerun()
            
        except Exception as e: 
            traceback.print_exc()
            mensagens.definir_mensagem("erro", "formulario", f"Não foi possível {modo_formulario.value.lower()} o produto: {str(e)}")
            st.rerun()

mensagens.exibir_mensagem("tabela")
    
st.subheader("Produtos cadastrados")
try: 
    df = pd.DataFrame(produtos)
    df["unidade"] = df["unidade"].map(lambda x: TipoUnidade[x].value)
    selecao = st.dataframe(df, width='stretch', hide_index=True, on_select="rerun", selection_mode="single-row")

except Exception as e: 
    mensagens.definir_mensagem("erro","tabela", "Erro ao carregar tabela: "+ str(e))

btn_editar_produto = st.button("Editar produto selecionado") 

if btn_editar_produto:
    if selecao.selection.rows:
        indice = selecao.selection.rows[0]

        st.session_state["produto_edicao"] = produtos[indice]
        modo_formulario = ModoFormulario.EDITAR
    else:
        mensagens.definir_mensagem("cuidado", "tabela", "Selecione um produto na tabela")
        
    st.rerun()
            
if st.button("Excluir produto selecionado"):
    if selecao.selection.rows:
        indice = selecao.selection.rows[0]
        produto_id = produtos[indice]["id"]
        try:
            produto_service.deletar_produto(produto_id)
            mensagens.definir_mensagem("sucesso", "tabela",  "Produto deletado com sucesso!")
        except Exception as e: 
            mensagens.definir_mensagem("erro", "tabela",  "Não foi possível deletar o produto: " + str(e))
    else:
        mensagens.definir_mensagem("cuidado","tabela",  "Selecione um produto na tabela")
        
    st.rerun()
