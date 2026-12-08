import streamlit as st
import pandas as pd
from utils import auth, mensagens
from services import itens_service
from entities.compra_item import CompraItem
from entities.venda_item import VendaItem
import traceback

auth.exibir_autenticacao()
usuario = auth.get_usuario()
compras = itens_service.listar_compras_abertas()
vendas = itens_service.listar_vendas_abertas()
produtos = itens_service.listar_produtos_ativos()

def inicializar_item_compra_formulario(compra, produto, quantidade, custo_unitario):
    compra_item = CompraItem()
    compra_item.compra_id = compra["id"]
    compra_item.produto_id = produto["id"]
    compra_item.quantidade = quantidade
    compra_item.custo_unitario = custo_unitario
    
    return compra_item
    
def inicializar_item_venda_formulario(venda, produto, quantidade, custo_unitario):
    venda_item = VendaItem()
    venda_item.venda_id = venda["id"]
    venda_item.produto_id = produto["id"]
    venda_item.quantidade = quantidade
    venda_item.preco_unitario = custo_unitario
    venda_item.custo_unitario = produto["custo_referencia"]
    
    return venda_item

st.set_page_config(page_title="Itens | Distribuidora ERP", layout="wide")
st.title("Itens")

venda_tab, compra_tab=st.tabs(["Itens de venda","Itens de compra"])

venda_tab.subheader("Formulário Item Venda")
compra_tab.subheader("Formulário Item Compra")
mensagens.exibir_mensagem("formulario")
for tab, listas, label in [(venda_tab, vendas, "Venda"), 
                           (compra_tab, compras, "Compra")]:
    try:
        with tab:
            if(produtos):
                with st.form(label):
                    if(tab == venda_tab):
                        venda = st.selectbox(label, vendas, format_func=lambda x:f"#{x['id']} · {x['data_venda']} · criado por · {x['criado_por']}")
                    else:
                        compra = st.selectbox(label, compras, format_func=lambda x:f"#{x['id']} · {x['data_compra']} · criado por · {x['criado_por']}")
                        
                    produto = st.selectbox("Produto", produtos, format_func=lambda x: f"{x['sku']} — {x['nome']} - {x['estoque']}", key=f"cp_{label}")
                    a,b=st.columns(2)
                    quantidade=a.number_input("Quantidade", min_value=0.0, step=1.0, key=f"quantidade_{label}")
                    custo=b.number_input("Custo unitário (R$)", min_value=0.0, step=0.5, key=f"custo_{label}")
                    
                    confirmar=st.form_submit_button(f"Adicionar Item {label}")
                    if confirmar:
                        try:
                            if tab == compra_tab:
                                compra_item = inicializar_item_compra_formulario(compra, produto, quantidade, custo)
                                        
                                itens_service.adicionar_item_a_compra(compra_item, usuario.get("email"))
                            else:
                                venda_item = inicializar_item_venda_formulario(venda, produto, quantidade, custo)
                                        
                                itens_service.adicionar_item_a_venda(venda_item, usuario.get("email"))
        
                            mensagens.definir_mensagem("sucesso", "formulario", f"Item {label} cadastrado. Estoque e financeiro atualizados.")
                                
                        except Exception as e:
                            mensagens.definir_mensagem("erro", "formulario", f"Não foi possível cadastrar o item: {str(e)}")
                        
                        st.rerun()
            else:
                st.markdown("Nenhum produto ativo ou cadastrado!")
    except Exception as e:
        mensagens.definir_mensagem("erro", "formulario", "Erro ao carregar formulário "+ str(e))
        st.rerun()
    
try:
    mensagens.exibir_mensagem("tabela_itens_compra")  
                 
    st.subheader("Itens de compra")
    itens_compras = itens_service.listar_itens_compra()
    df = pd.DataFrame(itens_compras)
    selecao_compra = st.dataframe(df, width="stretch", hide_index=True, on_select="rerun", selection_mode="single-row")
    btn_excluir_item_compra = st.button("Excluir Item Compra")
    
    mensagens.exibir_mensagem("tabela_itens_venda")  

    st.subheader("Itens de venda")
    itens_vendas = itens_service.listar_itens_venda()
    df = pd.DataFrame(itens_vendas)
    selecao_venda = st.dataframe(df, width="stretch", hide_index=True, on_select="rerun", selection_mode="single-row")
    btn_excluir_item_venda = st.button("Excluir Item Venda")
    
except Exception as e:
    mensagens.definir_mensagem("erro", "tabela_itens_compra", (str(e)))
    st.rerun()
    

if btn_excluir_item_compra:
    if selecao_compra.selection.rows:
        indice = selecao_compra.selection.rows[0]
        compra = itens_compras[indice]

        try:
            itens_service.excluir_item_compra(compra["id"], usuario["email"])
            mensagens.definir_mensagem("sucesso", "tabela_itens_compra", "Item Compra excluido com sucesso!")
        except Exception as e:
            traceback.print_exc()
            mensagens.definir_mensagem("erro", "tabela_itens_compra", "Não foi possível excluir item compra: " + str(e))
        
    else:
        mensagens.definir_mensagem("cuidado", "tabela_itens_compra", "Selecione um item compra na tabela")      
    st.rerun()

if btn_excluir_item_venda:
    if selecao_venda.selection.rows:
        indice = selecao_venda.selection.rows[0]
        item_venda = itens_vendas[indice]

        try:
            itens_service.excluir_item_venda(item_venda["id"], usuario["email"])
            mensagens.definir_mensagem("sucesso", "tabela_itens_venda", "Item Venda excluido com sucesso!")
        except Exception as e:
            traceback.print_exc()
            mensagens.definir_mensagem("erro", "tabela_itens_venda", "Não foi possível excluir item venda: " + str(e))
        
    else:
        mensagens.definir_mensagem("cuidado", "tabela_itens_venda", "Selecione um item venda na tabela")      
    st.rerun()