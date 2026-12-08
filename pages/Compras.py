import streamlit as st
import pandas as pd
from datetime import date, timedelta
from utils import auth
from enums.movimentacao_status import MovimentacaoStatus
from enums.modo_formulario import ModoFormulario
from services import compra_service, fornecedor_service, produto_service
from utils import mensagens
from entities.compra_item import CompraItem
from entities.compra import Compra
from decimal import Decimal

def inicializar_compra_pelo_formulario():
    compra = Compra()
    compra.fornecedor_id = fornecedor["id"]
    compra.numero_documento = documento
    compra.observacao = observacao
    compra.criado_por = usuario.get("email")
    
    return compra

auth.exibir_autenticacao()
usuario = auth.get_usuario()

st.set_page_config(page_title="Compras | Distribuidora ERP", layout="wide")

st.title("Compras")
st.subheader("Formulário Compra")
try:
    fornecedores = [x for x in fornecedor_service.listar_fornecedores_ativos()]
    produtos = [x for x in produto_service.listar_produtos_ativos()]
    
    if not fornecedores or not produtos:
        mensagens.definir_mensagem("cuidado", "select-boxes", texto="Cadastre ou ative ao menos um fornecedor e um produto antes de registrar compras.")
        mensagens.exibir_mensagem("select-boxes")   
             
    else:
        mensagens.exibir_mensagem("formulario")        
        with st.form("compra_form"):
            fornecedor = st.selectbox("Fornecedor", fornecedores, format_func=lambda x: x['razao_social'])
            documento = st.text_input("Número da nota / documento (opcional)")
            vencimento = st.date_input("Vencimento da conta a pagar", value=date.today()+timedelta(days=30))
            observacao = st.text_input("Observação")
                            
            st.markdown("**Itens da compra**")
            itens=[]
            for i in range(1,6):
                with st.expander(f"Item {i}", expanded=(i==1)):
                    p=st.selectbox("Produto", produtos, format_func=lambda x: f"{x['sku']} — {x['nome']}", key=f"cp_{i}")
                    a,b=st.columns(2)
                    quantidade=a.number_input("Quantidade", min_value=0.0, step=1.0, key=f"cq_{i}")
                    custo=b.number_input("Custo unitário (R$)", min_value=0.0, step=0.5, key=f"cc_{i}")
                    
                    if quantidade>0:
                        compra_item = CompraItem()
                        compra_item.produto_id = p["id"]
                        compra_item.quantidade = Decimal(str(quantidade))
                        compra_item.custo_unitario = Decimal(str(custo))
                        
                        itens.append(compra_item)
                    
            confirmar=st.form_submit_button(ModoFormulario.CADASTRAR.value+" Compra")

            if confirmar:
                try:
                    compra = inicializar_compra_pelo_formulario()
    
                    compra_id=compra_service.registrar_compra(compra,itens,vencimento)
                    mensagens.definir_mensagem("sucesso", "formulario", f"Compra #{compra_id} cadastrada. Estoque e financeiro atualizados.")
                    
                except Exception as e:
                    mensagens.definir_mensagem("erro", "formulario", f"Não foi possível cadastrar a compra: {str(e)}")
                
                st.rerun()
except Exception as e:
     mensagens.definir_mensagem("erro", "formulario", "Erro ao carregar formulário "+ str(e))
    
try:
    mensagens.exibir_mensagem("tabela")  
                 
    st.subheader("Histórico de compras")
    compras = compra_service.listar_compras()
    df = pd.DataFrame(compras)
    df["status"] = df["status"].map(lambda x: MovimentacaoStatus[x].value)
    df["data_compra"] = df["data_compra"].map(lambda x: x.strftime("%d/%m/%Y - %H:%M:%S"))
    selecao = st.dataframe(df, width="stretch", hide_index=True, on_select="rerun", selection_mode="single-row")
    
except Exception as e:
    mensagens.definir_mensagem("erro", "tabela", (str(e)))
    st.rerun()
    
btn_cancelar_compra = st.button("Cancelar Compra")
    
if btn_cancelar_compra:
    if selecao.selection.rows:
        indice = selecao.selection.rows[0]
        compra = compras[indice]
            
        if compra["status"] == MovimentacaoStatus.CANCELADA.name:
            mensagens.definir_mensagem("cuidado", "tabela", "Não é possível cancelar uma compra já cancelada")
        else:
            try:
                compra_service.cancelar_compra(compra["id"], usuario["email"])
                mensagens.definir_mensagem("sucesso", "tabela", "Compra cancelada com sucesso!")
            except Exception as e:
                mensagens.definir_mensagem("erro", "tabela", "Não foi possível cancelar compra: " + str(e))
    else:
        mensagens.definir_mensagem("cuidado", "tabela", "Selecione uma compra na tabela")
            
    st.rerun()
    
