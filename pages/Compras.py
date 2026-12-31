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
import traceback

auth.exibir_autenticacao()
usuario = auth.get_usuario()

def inicializar_compra_pelo_formulario():
    compra = Compra()
    compra.fornecedor_id = fornecedor["id"]
    compra.numero_documento = documento
    compra.observacao = observacao
    compra.criado_por = usuario.get("email")
    
    return compra

def limpar_formulario():
    st.session_state.pop("compra_em_edicao", None)
    st.session_state.pop("itens_iniciais", None)
    st.session_state["versao_form"] = st.session_state.get("versao_form", 0) + 1

def iniciar_atualizacao_no_formulario(compra):
    if compra["fornecedor_id"] not in [x["id"] for x in fornecedores]:
        raise ValueError("O fornecedor desta compra está inativo. Reative-o para atualizar.")

    limpar_formulario()
    st.session_state["compra_em_edicao"] = dict(compra)

def inicializar_tabela_de_itens(itens):
    nomes_por_id = {x["id"]: f"{x['sku']} — {x['nome']}" for x in produtos}

    if any(item["produto_id"] not in nomes_por_id for item in itens):
        limpar_formulario()
        raise ValueError("A compra tem produto inativo. Reative-o para atualizar.")

    st.session_state["itens_iniciais"] = [
        {
            "produto": nomes_por_id[item["produto_id"]],
            "quantidade": float(item["quantidade"]),
            "custo_unitario": float(item["custo_unitario"]),
        }
        for item in itens
    ]

def montar_itens(tabela, produtos_por_nome):
    itens = []
    for numero, linha in enumerate(tabela.to_dict("records"), start=1):
        nome = linha["produto"]
        quantidade = linha["quantidade"]
        custo = linha["custo_unitario"]

        if pd.isna(nome) or pd.isna(quantidade) or pd.isna(custo) or quantidade <= 0:
            raise ValueError(f"Item {numero} incompleto. Preencha produto, quantidade e custo, ou exclua a linha.")

        compra_item = CompraItem()
        compra_item.produto_id = produtos_por_nome[nome]["id"]
        compra_item.quantidade = Decimal(str(quantidade))
        compra_item.custo_unitario = Decimal(str(custo))
        itens.append(compra_item)

    if not itens:
        raise ValueError("Adicione ao menos um item à compra.")

    return itens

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
        versao = st.session_state.setdefault("versao_form", 0)
        em_edicao = st.session_state.get("compra_em_edicao")
        dados = em_edicao or {}
        ids_fornecedores = [x["id"] for x in fornecedores]
        indice_fornecedor = ids_fornecedores.index(dados["fornecedor_id"]) if em_edicao else 0
        itens_iniciais = st.session_state.get(
            "itens_iniciais", [{"produto": None, "quantidade": 1.0, "custo_unitario": 0.0}]
        )
        modo = ModoFormulario.EDITAR if em_edicao else ModoFormulario.CADASTRAR
        
        produtos_por_nome = {f"{x['sku']} — {x['nome']}": x for x in produtos}

        with st.form("compra_form"):
            fornecedor = st.selectbox("Fornecedor", fornecedores, index=indice_fornecedor, format_func=lambda x: x['razao_social'], key=f"fornecedor_{versao}")
            documento = st.text_input("Número da nota / documento (opcional)", value=dados.get("numero_documento") or "", key=f"documento_{versao}")
            vencimento = st.date_input("Vencimento da conta a pagar", value=dados.get("vencimento") or date.today()+timedelta(days=30), key=f"vencimento_{versao}")
            observacao = st.text_input("Observação", value=dados.get("observacao") or "", key=f"observacao_{versao}")
                            
            st.markdown("**Itens da compra**")
            st.caption("Use o + da tabela para adicionar itens. Para excluir, selecione a linha e clique na lixeira.")
            tabela_itens = st.data_editor(
                pd.DataFrame(itens_iniciais, columns=["produto", "quantidade", "custo_unitario"]),
                key=f"itens_{versao}",
                num_rows="dynamic",
                hide_index=True,
                width="stretch",
                column_config={
                    "produto": st.column_config.SelectboxColumn(
                        "Produto", options=list(produtos_por_nome), width="large"
                    ),
                    "quantidade": st.column_config.NumberColumn(
                        "Quantidade", min_value=0.0, step=1.0, default=1.0
                    ),
                    "custo_unitario": st.column_config.NumberColumn(
                        "Custo unitário (R$)", min_value=0.0, step=0.01, default=0.0, format="%.2f"
                    ),
                },
            )
                                
            confirmar=st.form_submit_button(modo.value+" Compra")

            if confirmar:
                try:
                    itens = montar_itens(tabela_itens, produtos_por_nome)
                    compra = inicializar_compra_pelo_formulario()
    
                    if em_edicao:
                        compra.id = em_edicao["id"]
                        compra_service.atualizar_compra(compra,itens,vencimento)
                        texto = f"Compra #{compra.id} atualizada."
                    else:
                        compra_id=compra_service.registrar_compra(compra,itens,vencimento)
                        texto = f"Compra #{compra_id} cadastrada. Estoque e financeiro atualizados."

                    mensagens.definir_mensagem("sucesso", "formulario", texto)
                    limpar_formulario()
                    
                except Exception as e:
                    traceback.print_exc()
                    mensagens.definir_mensagem("erro", "formulario", f"Não foi possível salvar a compra: {str(e)}")
                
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
    
btn_atualizar_compra = st.button("Editar Compra")
btn_cancelar_compra = st.button("Cancelar Compra")

if btn_atualizar_compra:
    if selecao.selection.rows:
        indice = selecao.selection.rows[0]
        compra = compras[indice]
            
        if compra["status"] == MovimentacaoStatus.CANCELADA.name:
            mensagens.definir_mensagem("cuidado", "tabela", "Não é possível editar uma compra já cancelada")
        else:
            try:
                compra = compra_service.obter_compra_por_id(compra["id"])
                iniciar_atualizacao_no_formulario(compra)
                itens = compra_service.obter_itens_por_compra_id(compra["id"])
                inicializar_tabela_de_itens(itens)
            except Exception as e:
                limpar_formulario()
                mensagens.definir_mensagem("erro", "tabela", "Não foi possível obter a compra: " + str(e))
    else:
        mensagens.definir_mensagem("cuidado", "tabela", "Selecione uma compra na tabela")
            
    st.rerun()
    
if btn_cancelar_compra:
    if selecao.selection.rows:
        indice = selecao.selection.rows[0]
        compra = compras[indice]
            
        if compra["status"] == MovimentacaoStatus.CANCELADA.name:
            mensagens.definir_mensagem("cuidado", "tabela", "Não é possível cancelar uma compra já cancelada")
        else:
            try:
                compra_service.cancelar_compra(compra["id"], usuario["email"])
                if st.session_state.get("compra_em_edicao", {}).get("id") == compra["id"]:
                    limpar_formulario()
                mensagens.definir_mensagem("sucesso", "tabela", "Compra cancelada com sucesso!")
            except Exception as e:
                mensagens.definir_mensagem("erro", "tabela", "Não foi possível cancelar compra: " + str(e))
    else:
        mensagens.definir_mensagem("cuidado", "tabela", "Selecione uma compra na tabela")
            
    st.rerun()