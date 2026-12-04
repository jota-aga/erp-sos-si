
from decimal import Decimal, InvalidOperation
from datetime import date, timedelta

from db.connection import transaction
from repositories import (
    cliente_repository,
    estoque_saldo_repository,
    estoque_movimentacao_repository,
    produto_repository,
    venda_repository,
    venda_item_repository,
    conta_financeira_repository,
    financeiro_repository
)
from enums.tipo_movimentacao_estoque import TipoMovimentacaoNoEstoque
from enums.status_conta_financeira import StatusDaContaFinanceira
from enums.movimentacao_status import MovimentacaoStatus


def preparar_itens(itens):
    if not itens:
        raise ValueError("Adicione ao menos um item à venda.")

    itens_preparados = []

    for item in itens:
        try:
            produto_id = int(item["produto_id"])
            quantidade = Decimal(str(item["quantidade"]))
            preco_unitario = Decimal(str(item["preco_unitario"]))
        except (KeyError, TypeError, ValueError, InvalidOperation):
            raise ValueError("Dados inválidos nos itens da venda.")

        if not quantidade.is_finite() or quantidade <= 0:
            raise ValueError("A quantidade deve ser positiva.")

        if not preco_unitario.is_finite() or preco_unitario < 0:
            raise ValueError("O preço unitário não pode ser negativo.")

        itens_preparados.append({
            "produto_id": produto_id,
            "quantidade": quantidade,
            "preco_unitario": preco_unitario
        })

    return itens_preparados


def _calcular_total_preparado(itens):
    total = sum(
        item["quantidade"] * item["preco_unitario"]
        for item in itens
    ).quantize(Decimal("0.01"))

    if total <= 0:
        raise ValueError("O total da venda deve ser maior que zero.")

    return total


def calcular_total(itens):
    itens_preparados = preparar_itens(itens)
    return _calcular_total_preparado(itens_preparados)


def agrupar_quantidades(itens):
    quantidades = {}

    for item in itens:
        produto_id = item["produto_id"]

        quantidades[produto_id] = (
            quantidades.get(produto_id, Decimal("0"))
            + item["quantidade"]
        )

    return quantidades


def validar_estoque(itens, conn):
    quantidades = agrupar_quantidades(itens)

    for produto_id in sorted(quantidades):
        if not produto_repository.obter_ativo(produto_id, conn):
            raise ValueError(
                f"Produto {produto_id} não encontrado ou inativo."
            )

        saldo = Decimal(str(
            estoque_saldo_repository.bloquear_saldo(produto_id, conn)
        ))

        if saldo < quantidades[produto_id]:
            raise ValueError(
                f"Estoque insuficiente para o produto {produto_id}. "
                f"Disponível: {saldo}; "
                f"solicitado: {quantidades[produto_id]}."
            )


def registrar_item_venda(venda_id, item, usuario_email, conn):
    produto_id = item["produto_id"]
    quantidade = item["quantidade"]
    preco = item["preco_unitario"]

    custo = produto_repository.obter_custo_referencia(
        str(produto_id)
    )

    venda_item_repository.inserir_item(
        venda_id,
        produto_id,
        quantidade,
        preco,
        custo,
        conn
    )

    saldo = estoque_saldo_repository.baixar_quantidade(
        produto_id,
        quantidade,
        conn
    )

    estoque_movimentacao_repository.registrar_movimentacao(
        produto_id,
        TipoMovimentacaoNoEstoque.SAIDA_VENDA.name,
        quantidade,
        saldo,
        usuario_email,
        None,
        venda_id,
        f"Venda #{venda_id}",
        conn
    )


def registrar_venda(
    cliente_id,
    itens,
    observacao=None,
    usuario_email=None,
    vencimento=None
):
    itens_preparados = preparar_itens(itens)
    total = _calcular_total_preparado(itens_preparados)

    vencimento = vencimento or date.today() + timedelta(days=7)

    with transaction() as conn:

        if not cliente_repository.obter_ativo(cliente_id, conn):
            raise ValueError("Cliente não encontrado ou inativo.")

        validar_estoque(itens_preparados, conn)

        venda_id = venda_repository.inserir(
            cliente_id,
            observacao or None,
            total,
            usuario_email,
            conn
        )

        for item in itens_preparados:
            registrar_item_venda(
                venda_id,
                item,
                usuario_email,
                conn
            )

        conta_financeira_repository.criar_conta_venda(
            venda_id,
            f"Venda #{venda_id}",
            total,
            vencimento,
            cliente_id,
            conn
        )

    return venda_id

def reverter_registro_venda(venda_id, usuario_email, conn):
    venda_itens = venda_item_repository.listar_venda_itens_por_venda_id(
        venda_id,
        conn
    )

    if not venda_itens:
        raise ValueError("A venda não possui itens para estornar.")

    for item in venda_itens:
        produto_id = item["produto_id"]
        quantidade = Decimal(str(item["quantidade"]))

        saldo = estoque_saldo_repository.adicionar_quantidade(
            produto_id,
            quantidade,
            conn
        )

        estoque_movimentacao_repository.registrar_movimentacao(
            produto_id,
            TipoMovimentacaoNoEstoque.ESTORNO_VENDA.name,
            quantidade,
            saldo,
            usuario_email,
            None,
            venda_id,
            f"Estorno da venda #{venda_id}",
            conn
        )
        
def validar_conta_financeira(venda_id, conn):
    conta_financeira = conta_financeira_repository.obter_por_venda_id(venda_id, conn)
            
    if(conta_financeira["status"] != StatusDaContaFinanceira.ABERTA.name):
        raise ValueError("Conta Financeira já foi cancelada, recebida totalmente ou recebida parcialmente")
    


def cancelar_venda(venda_id, usuario_email=None):
    with transaction() as conn:

        venda = venda_repository.obter_por_id_com_bloqueio(
            venda_id,
            conn
        )

        if not venda:
            raise ValueError("Compra não encontrada.")

        if venda["status"] == "CANCELADA":
            raise ValueError("Esta venda já foi cancelada.")
        
        validar_conta_financeira(venda_id, conn)

        reverter_registro_venda(
            venda_id,
            usuario_email,
            conn
        )

        conta_financeira_repository.atualizar_status_tipo_venda(
            venda_id,
            StatusDaContaFinanceira.CANCELADA.name,
            conn
        )

        venda_repository.atualizar_status(
            venda_id,
            MovimentacaoStatus.CANCELADA.name,
            conn
        )
        
def listar_vendas():
    return venda_repository.listar()
