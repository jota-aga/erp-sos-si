import streamlit as st
import pandas as pd
from utils import auth
from enums.tipo_unidade import TipoUnidade
from enums.modo_formulario import ModoFormulario
from services import produto_service, categoria_service
from utils import mensagens

st.set_page_config(page_title="Cadastros | Distribuidora ERP", layout="wide")

auth.exibir_autenticacao()

def obter_dados_formulario(
    sku, nome, categoria, unidade,
    volume, custo, preco, minimo, ativo=None
):
    return {
        "sku": sku.strip() if sku else None,
        "nome": nome.strip() if nome else None,
        "categoria_id": categoria["id"] if categoria else None,
        "unidade": unidade,
        "volume_ml": int(volume) or None,
        "custo_referencia": custo,
        "preco_venda": preco,
        "estoque_minimo": minimo,
        "ativo": ativo
    }

st.title("Produtos")

st.subheader("Formulário Produto")

if st.button("Novo Produto"):
    st.session_state["produto_edicao"] = None
    st.rerun()
    
produto_selecionado = st.session_state.get("produto_edicao")

modo_formulario = ModoFormulario.CADASTRAR if produto_selecionado is None else ModoFormulario.EDITAR

categorias = categoria_service.listar_categorias_ativas()
produtos = produto_service.listar_produtos()

with st.form("produto_form", clear_on_submit=True):
    mensagens.exibir_mensagem("formulario")
    
    categoria_atual = None

    if produto_selecionado:
        categoria_atual = next(
            (c for c in categorias if c["nome"] == produto_selecionado["categoria"]),
            None
        )

    unidades = [u.name for u in TipoUnidade]

    a, b = st.columns(2)
        
    sku = a.text_input(
        "SKU / código *",
        value=produto_selecionado["sku"] if produto_selecionado else ""
    )

    nome = b.text_input(
        "Nome do produto *",
        value=produto_selecionado["nome"] if produto_selecionado else ""
    )

    categoria = st.selectbox(
        "Categoria",
        options=[None] + categorias,
        index=categorias.index(categoria_atual) + 1 if categoria_atual else 0,
        format_func=lambda x: "Sem categoria" if x is None else x["nome"]
    )

    a, b, c, d = st.columns(4)

    unidade = a.selectbox(
        "Unidade",
        options=unidades,
        index=unidades.index(produto_selecionado["unidade"]) if produto_selecionado else 0
    )

    volume = b.number_input(
        "Volume (ml)",
        min_value=0,
        step=100,
        value=produto_selecionado["volume_ml"] or 0 if produto_selecionado else 0
    )

    custo = c.number_input(
        "Custo de referência (R$)",
        min_value=0.0,
        step=0.5,
        value=float(produto_selecionado["custo_referencia"]) if produto_selecionado else 0.0
    )

    preco = d.number_input(
        "Preço de venda (R$)",
        min_value=0.0,
        step=0.5,
        value=float(produto_selecionado["preco_venda"]) if produto_selecionado else 0.0
    )
    
    a,b = st.columns(2)

    minimo = a.number_input(
        "Estoque mínimo",
        min_value=0.0,
        step=1.0,
        value=float(produto_selecionado["estoque_minimo"]) if produto_selecionado else 0.0
    )
    
    ativo = True
    if(modo_formulario == ModoFormulario.EDITAR):
        ativo_atual = produto_selecionado["ativo"]
        opcoes_ativo = [True, False]
        ativo = b.selectbox("Ativo",
                    options=opcoes_ativo,
                    index= opcoes_ativo.index(ativo_atual))

    
    ok = st.form_submit_button(modo_formulario.value + " produto")
    
    if ok:
        try:
            dados = obter_dados_formulario(sku, nome, categoria, unidade, volume, custo, preco, minimo, ativo)
            produto_id = produto_selecionado["id"] if produto_selecionado else None
            
            produto_service.salvar_produto(dados, produto_id)
            
            if modo_formulario == ModoFormulario.CADASTRAR:
                mensagens.definir_mensagem("sucesso", "formulario", "Produto cadastrado com sucesso!")
                
            elif modo_formulario == ModoFormulario.EDITAR:
                st.session_state["produto_edicao"] = None
                modo_formulario = ModoFormulario.CADASTRAR
                mensagens.definir_mensagem("sucesso", "formulario", "Produto editado com sucesso!")
                
            st.rerun()
            
        except Exception as e: 
            mensagens.definir_mensagem("erro", "formulario", str(e))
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
