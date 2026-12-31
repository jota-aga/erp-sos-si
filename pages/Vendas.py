import streamlit as st
import pandas as pd
from datetime import date, timedelta
from utils import auth
from services import cliente_service, produto_service, venda_service
from enums.movimentacao_status import MovimentacaoStatus
from enums.modo_formulario import ModoFormulario
from utils import mensagens
from entities.venda import Venda
from entities.venda_item import VendaItem
from decimal import Decimal
import traceback

COLUNAS_ITENS = ["produto", "quantidade", "preco_unitario"]

def nome_produto(produto):
    return f"{produto['sku']} — {produto['nome']} (estoque: {produto['estoque']})"

def iniciar_venda_do_formulario():
    venda = Venda()
    venda.cliente_id = cliente["id"]
    venda.observacao = observacao
    venda.criado_por = usuario.get("email")
    return venda

def limpar_formulario():
    st.session_state.pop("venda_em_edicao", None)
    st.session_state.pop("itens_venda_iniciais", None)
    st.session_state["versao_venda"] = st.session_state.get("versao_venda", 0) + 1

def iniciar_atualizacao_no_formulario(venda):
    if venda["cliente_id"] not in [x["id"] for x in clientes]:
        raise ValueError("O cliente desta venda está inativo. Reative-o para atualizar.")
    limpar_formulario()
    st.session_state["venda_em_edicao"] = dict(venda)

def inicializar_tabela_de_itens(itens):
    nomes_por_id = {x["id"]: nome_produto(x) for x in produtos}
    if any(item["produto_id"] not in nomes_por_id for item in itens):
        raise ValueError("A venda tem produto inativo. Reative-o para atualizar.")

    st.session_state["itens_venda_iniciais"] = [
        {
            "produto": nomes_por_id[item["produto_id"]],
            "quantidade": float(item["quantidade"]),
            "preco_unitario": float(item["preco_unitario"]),
        }
        for item in itens
    ]

def montar_itens(tabela, produtos_por_nome):
    itens = []
    for numero, linha in enumerate(tabela.to_dict("records"), start=1):
        nome = linha["produto"]
        quantidade = linha["quantidade"]
        preco = linha["preco_unitario"]

        if pd.isna(nome) or pd.isna(quantidade) or quantidade <= 0:
            raise ValueError(f"Item {numero} incompleto. Preencha produto e quantidade, ou exclua a linha.")

        produto = produtos_por_nome[nome]
        if pd.isna(preco):
            preco = produto["preco_venda"]

        item = VendaItem()
        item.produto_id = produto["id"]
        item.quantidade = Decimal(str(quantidade))
        item.preco_unitario = Decimal(str(preco))
        itens.append(item)

    if not itens:
        raise ValueError("Adicione ao menos um item à venda.")
    return itens

auth.exibir_autenticacao()
usuario = auth.get_usuario()

st.set_page_config(page_title="Vendas | Distribuidora ERP", layout="wide")

st.title("Vendas")
st.subheader("Formulário Venda")
clientes, produtos = [], []
try:
    clientes = list(cliente_service.listar_clientes_ativos())
    produtos = list(produto_service.listar_produtos_ativos())

    if not clientes or not produtos:
        mensagens.definir_mensagem("cuidado", "select-boxes", "Cadastre ao menos um cliente e um produto antes de registrar vendas.")
        mensagens.exibir_mensagem("select-boxes")
    else:
        mensagens.exibir_mensagem("formulario")
        versao = st.session_state.setdefault("versao_venda", 0)
        em_edicao = st.session_state.get("venda_em_edicao")
        dados = em_edicao or {}
        ids_clientes = [x["id"] for x in clientes]
        indice_cliente = ids_clientes.index(dados["cliente_id"]) if em_edicao else 0
        produtos_por_nome = {nome_produto(x): x for x in produtos}
        itens_iniciais = st.session_state.get(
            "itens_venda_iniciais", [{"produto": None, "quantidade": 1.0, "preco_unitario": None}]
        )
        modo = ModoFormulario.EDITAR if em_edicao else ModoFormulario.CADASTRAR

        if em_edicao:
            st.info(f"Atualizando a venda #{em_edicao['id']}")

        with st.form("venda_form"):
            cliente = st.selectbox("Cliente", clientes, index=indice_cliente, format_func=lambda x: x["nome"], key=f"cliente_{versao}")
            vencimento = st.date_input("Vencimento da conta a receber", value=dados.get("vencimento") or date.today()+timedelta(days=7), key=f"venc_venda_{versao}")
            observacao = st.text_input("Observação", value=dados.get("observacao") or "", key=f"obs_venda_{versao}")

            st.markdown("**Itens da venda**")
            st.caption("Use o + para adicionar itens. Preço em branco usa o preço do cadastro.")
            tabela_itens = st.data_editor(
                pd.DataFrame(itens_iniciais, columns=COLUNAS_ITENS),
                key=f"itens_venda_{versao}",
                num_rows="dynamic",
                hide_index=True,
                width="stretch",
                column_config={
                    "produto": st.column_config.SelectboxColumn("Produto", options=list(produtos_por_nome), width="large"),
                    "quantidade": st.column_config.NumberColumn("Quantidade", min_value=0.0, step=1.0, default=1.0),
                    "preco_unitario": st.column_config.NumberColumn("Preço unitário (R$)", min_value=0.0, step=0.01, format="%.2f"),
                },
            )

            if st.form_submit_button(modo.value + " Venda"):
                try:
                    itens = montar_itens(tabela_itens, produtos_por_nome)
                    venda = iniciar_venda_do_formulario()

                    if em_edicao:
                        venda.id = em_edicao["id"]
                        venda_service.atualizar_venda(venda, itens, vencimento)
                        texto = f"Venda #{venda.id} atualizada."
                    else:
                        venda_id = venda_service.registrar_venda(venda, itens, vencimento)
                        texto = f"Venda #{venda_id} registrada. Estoque e financeiro atualizados."

                    mensagens.definir_mensagem("sucesso", "formulario", texto)
                    limpar_formulario()
                except Exception as e:
                    traceback.print_exc()
                    mensagens.definir_mensagem("erro", "formulario", f"Não foi possível salvar a venda: {e}")

                st.rerun()

        if em_edicao and st.button("Descartar edição"):
            limpar_formulario()
            st.rerun()
except Exception as e:
    st.error(f"Erro ao carregar formulário: {e}")

vendas, selecao = [], None
try:
    mensagens.exibir_mensagem("tabela")
    st.subheader("Histórico de vendas")
    vendas = venda_service.listar_vendas()
    df = pd.DataFrame(vendas)
    if not df.empty:
        df["status"] = df["status"].map(lambda x: MovimentacaoStatus[x].value)
        df["data_venda"] = df["data_venda"].map(lambda x: x.strftime("%d/%m/%Y - %H:%M:%S"))
    selecao = st.dataframe(df, width="stretch", hide_index=True, selection_mode="single-row", on_select="rerun")
except Exception as e:
    st.error(f"Erro ao carregar tabela: {e}")

coluna_atualizar, coluna_cancelar = st.columns(2)
btn_atualizar = coluna_atualizar.button("Atualizar Venda")
btn_cancelar = coluna_cancelar.button("Cancelar Venda")

if btn_atualizar or btn_cancelar:
    if not selecao or not selecao.selection.rows:
        mensagens.definir_mensagem("cuidado", "tabela", "Selecione uma venda na tabela")
    else:
        venda = vendas[selecao.selection.rows[0]]

        if venda["status"] == MovimentacaoStatus.CANCELADA.name:
            mensagens.definir_mensagem("cuidado", "tabela", "Esta venda já está cancelada")
        elif btn_atualizar:
            try:
                iniciar_atualizacao_no_formulario(venda_service.obter_venda_por_id(venda["id"]))
                inicializar_tabela_de_itens(venda_service.obter_itens_por_venda_id(venda["id"]))
            except Exception as e:
                limpar_formulario()
                mensagens.definir_mensagem("erro", "tabela", f"Não foi possível obter a venda: {e}")
        else:
            try:
                venda_service.cancelar_venda(venda["id"], usuario["email"])
                if st.session_state.get("venda_em_edicao", {}).get("id") == venda["id"]:
                    limpar_formulario()
                mensagens.definir_mensagem("sucesso", "tabela", "Venda cancelada com sucesso!")
            except Exception as e:
                mensagens.definir_mensagem("erro", "tabela", f"Erro ao cancelar venda: {e}")

    st.rerun()