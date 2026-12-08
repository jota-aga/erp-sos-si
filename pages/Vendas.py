import streamlit as st
import pandas as pd
from datetime import date, timedelta
from utils import auth
from services import venda_service
from enums.movimentacao_status import MovimentacaoStatus
from enums.modo_formulario import ModoFormulario
from services import cliente_service, produto_service, venda_service
from utils import mensagens
from entities.venda import Venda
from entities.venda_item import VendaItem
from decimal import Decimal

def iniciar_venda_do_formulario():
    venda = Venda()
    venda.cliente_id = cliente["id"]
    venda.observacao = observacao
    venda.criado_por = usuario.get("email")
    
    return venda

auth.exibir_autenticacao()
usuario = auth.get_usuario()

st.set_page_config(page_title="Vendas | Distribuidora ERP", layout="wide")

st.title("Vendas")
st.subheader("Formulário Venda")
try:    
    clientes=[x for x in cliente_service.listar_clientes_ativos()]
    produtos=[x for x in produto_service.listar_produtos_ativos()]
    if not clientes or not produtos:
        mensagens.definir_mensagem("cuidado", "select-boxes", "Cadastre ao menos um cliente e um produto antes de registrar vendas.")
        mensagens.exibir_mensagem("select-boxes")
    else:
        with st.form("venda_form"):
            mensagens.exibir_mensagem("formulario")
            
            cliente=st.selectbox("Cliente", clientes, format_func=lambda x:x['nome'])
            vencimento=st.date_input("Vencimento da conta a receber", value=date.today()+timedelta(days=7))
            observacao=st.text_input("Observação")
            st.markdown("**Itens da venda**")
            itens=[]
            for i in range(1,6):
                with st.expander(f"Item {i}", expanded=(i==1)):
                    produto=st.selectbox("Produto", produtos, format_func=lambda x:f"{x['sku']} — {x['nome']} (estoque: {x['estoque']})", key=f"vp_{i}")
                    a,b=st.columns(2)
                    quantidade=a.number_input("Quantidade", min_value=0.0, step=1.0, key=f"vq_{i}")
                    preco_unitario=b.number_input("Preço unitário (R$)", min_value=0.0, value=float(produto['preco_venda']), step=0.5, key=f"vpr_{i}")
                    if quantidade>0:
                        venda_item = VendaItem()
                        venda_item.produto_id = produto["id"]
                        venda_item.quantidade = Decimal(str(quantidade))
                        venda_item.preco_unitario = Decimal(str(preco_unitario))
                        
                        itens.append(venda_item)
            confirmar=st.form_submit_button(ModoFormulario.CADASTRAR.value+" Venda")
            if confirmar:
                try:
                    venda = iniciar_venda_do_formulario()
                    venda_id=venda_service.registrar_venda(venda, itens, vencimento)
                    mensagens.definir_mensagem("sucesso", "formulario", f"Venda #{venda_id} registrada. Estoque e financeiro atualizados.")
                except Exception as e: 
                    mensagens.definir_mensagem("erro", "formulario", f"Não foi possível registrar a venda: {str(e)}")
                    
                st.rerun()
except Exception as e:
    mensagens.definir_mensagem("erro", "formulario", str(e))
    
try:
    mensagens.exibir_mensagem("tabela")      
    st.subheader("Histórico de vendas")
    vendas = venda_service.listar_vendas()
    df = pd.DataFrame(vendas)
    df["status"] = df["status"].map(lambda x: MovimentacaoStatus[x].value)
    df["data_venda"] = df["data_venda"].map(lambda x: x.strftime("%d/%m/%Y - %H:%M:%S"))

    selecao = st.dataframe(df, width='stretch', hide_index=True, selection_mode="single-row", on_select="rerun")
    
except Exception as e:
    mensagens.definir_mensagem("erro", "tabela", "Erro ao carregar tabela: " + str(e))
    
btn_cancelar_venda = st.button("Cancelar Venda")
        
if btn_cancelar_venda:
    if selecao.selection.rows:
        indice = selecao.selection.rows[0]
        venda = vendas[indice]
                
        if venda["status"] == MovimentacaoStatus.CANCELADA.name:
            mensagens.definir_mensagem("cuidado", "tabela", "Não é possível cancelar uma venda já cancelada")
        else:
            try:
                venda_service.cancelar_venda(venda["id"], usuario["email"])
                mensagens.definir_mensagem("sucesso", "tabela", "Venda cancelada com sucesso!")

            except Exception as e:
                mensagens.definir_mensagem("erro", "tabela", "Erro ao canelar venda: "+str(e))
                
    else:
        mensagens.definir_mensagem("cuidado", "tabela", "Selecione uma venda na tabela")
                
    st.rerun()
    
