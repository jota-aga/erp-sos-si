from decimal import Decimal
from datetime import date, timedelta
from db.connection import transaction
from repositories import estoque_saldo_repository, estoque_movimentacao_repository, fornecedor_repository, compra_repository,compra_item_repository, produto_repository, financeiro_repository, conta_financeira_repository
from enums.tipo_movimentacao_estoque import TipoMovimentacaoNoEstoque 
from enums.status_conta_financeira import StatusDaContaFinanceira 
from enums.movimentacao_status import MovimentacaoStatus  

def preparar_itens(itens):
    if not itens:
        raise ValueError("Adicione ao menos um item à compra.")

    itens_preparados = []

    for item in itens:
        try:
            produto_id = item["produto_id"]
            quantidade = Decimal(str(item["quantidade"]))
            custo_unitario = Decimal(str(item["custo_unitario"]))
        except Exception as e:
            raise ValueError("Dados inválidos nos itens da compra.")

        if not quantidade.is_finite() or quantidade <= 0:
            raise ValueError("A quantidade deve ser positiva.")

        if not custo_unitario.is_finite() or custo_unitario < 0:
            raise ValueError("O custo unitário não pode ser negativo.")

        itens_preparados.append({
            "produto_id": produto_id,
            "quantidade": quantidade,
            "custo_unitario": custo_unitario
        })

    return itens_preparados

def calcular_total(itens):
    itens_preparados = preparar_itens(itens)

    total = sum(
        item["quantidade"] * item["custo_unitario"]
        for item in itens_preparados
    ).quantize(Decimal("0.01"))

    if total <= 0:
        raise ValueError("O total da compra deve ser maior que zero.")

    return total

def registrar_item_compra(compra_id, item, usuario_email, conn):
    produto_id = item["produto_id"]
    quantidade = item["quantidade"]
    custo = item["custo_unitario"]

    if not produto_repository.obter_ativo(produto_id, conn):
        raise ValueError(f"Produto {produto_id} não encontrado ou inativo.")

    compra_item_repository.inserir_item(
        compra_id, produto_id, quantidade, custo, conn
    )

    saldo = estoque_saldo_repository.adicionar_quantidade(
        produto_id, quantidade, conn
    )

    estoque_movimentacao_repository.registrar_movimentacao(
        produto_id,
        TipoMovimentacaoNoEstoque.ENTRADA_COMPRA.name,
        quantidade,
        saldo,
        usuario_email,
        compra_id,
        None,
        f"Compra #{compra_id}",
        conn
    )

    produto_repository.atualizar_custo(custo, produto_id, conn)


def registrar_compra(
    fornecedor_id,
    itens,
    documento=None,
    observacao=None,
    usuario_email=None,
    vencimento=None
):
    itens_preparados = preparar_itens(itens)
    total = calcular_total(itens_preparados)

    vencimento = vencimento or date.today() + timedelta(days=30)

    with transaction() as conn:

        if not fornecedor_repository.obter_ativo(fornecedor_id, conn):
            raise ValueError("Fornecedor não encontrado ou inativo.")

        compra_id = compra_repository.inserir(
            fornecedor_id,
            documento,
            observacao,
            total,
            usuario_email,
            conn
        )

        for item in itens_preparados:
            registrar_item_compra(
                compra_id, item, usuario_email, conn
            )

        conta_financeira_repository.criar_conta_compra(
            compra_id,
            f"Compra #{compra_id}",
            total,
            vencimento,
            fornecedor_id,
            conn
        )

    return compra_id

def reverter_registro_compra(compra_id, usuario_email, conn):
    compra_itens = compra_item_repository.listar_compra_itens_por_compra_id(
        compra_id,
        conn
    )

    if not compra_itens:
        raise ValueError("A compra não possui itens para estornar.")

    for item in compra_itens:
        produto_id = item["produto_id"]
        quantidade = Decimal(str(item["quantidade"]))

        quantidade_estoque = estoque_saldo_repository.bloquear_saldo(
            produto_id,
            conn
        )
        
        if(quantidade > quantidade_estoque):
            raise ValueError("Não é possível realizar o estorno, pois estoque é menor.")

        saldo = estoque_saldo_repository.baixar_quantidade(
            produto_id,
            quantidade,
            conn
        )

        estoque_movimentacao_repository.registrar_movimentacao(
            produto_id,
            TipoMovimentacaoNoEstoque.ESTORNO_COMPRA.name,
            quantidade,
            saldo,
            usuario_email,
            compra_id,
            None,
            f"Estorno da compra #{compra_id}",
            conn
        )
        
def validar_conta_financeira(compra_id, conn):
    conta_financeira = conta_financeira_repository.obter_por_compra_id(compra_id, conn)
            
    if(conta_financeira["status"] != StatusDaContaFinanceira.ABERTA.name):
        raise ValueError("Conta Financeira já foi cancelada, paga totalmente ou paga parcialmente")
    


def cancelar_compra(compra_id, usuario_email=None):
    with transaction() as conn:

        compra = compra_repository.obter_por_id_com_bloqueio(
            compra_id,
            conn
        )

        if not compra:
            raise ValueError("Compra não encontrada.")

        if compra["status"] == "CANCELADA":
            raise ValueError("Esta compra já foi cancelada.")
        
        validar_conta_financeira(compra_id, conn)

        reverter_registro_compra(
            compra_id,
            usuario_email,
            conn
        )

        conta_financeira_repository.atualizar_status_tipo_compra(
            compra_id,
            StatusDaContaFinanceira.CANCELADA.name,
            conn
        )

        compra_repository.atualizar_status(
            compra_id,
            MovimentacaoStatus.CANCELADA.name,
            conn
        )
        
def listar_compras():
    return compra_repository.listar()