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


def validar_itens(itens):
    if not itens:
        raise ValueError("Adicione ao menos um item à venda.")

    for item in itens:
        if not item.quantidade.is_finite() or item.quantidade <= 0:
            raise ValueError("A quantidade deve ser positiva.")

        if not item.preco_unitario.is_finite() or item.preco_unitario < 0:
            raise ValueError("O preço unitário não pode ser negativo.")

    return itens

def _calcular_total_preparado(itens):
    total = sum(
        item.quantidade * item.preco_unitario
        for item in itens
    ).quantize(Decimal("0.01"))

    if total <= 0:
        raise ValueError("O total da venda deve ser maior que zero.")

    return total


def agrupar_quantidades(itens):
    quantidades = {}

    for item in itens:
        produto_id = item.produto_id

        quantidades[produto_id] = (
            quantidades.get(produto_id, Decimal("0"))
            + item.quantidade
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
    produto_id = item.produto_id
    quantidade = item.quantidade
    preco = item.preco_unitario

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


def registrar_venda(venda,itens,vencimento=None):
    validar_itens(itens)
    total = _calcular_total_preparado(itens)

    vencimento = vencimento or date.today() + timedelta(days=7)

    with transaction() as conn:

        if not cliente_repository.obter_ativo(venda.cliente_id, conn):
            raise ValueError("Cliente não encontrado ou inativo.")

        validar_estoque(itens, conn)

        venda_id = venda_repository.inserir(
            venda.cliente_id,
            venda.observacao,
            total,
            venda.criado_por,
            conn
        )

        for item in itens:
            registrar_item_venda(
                venda_id,
                item,
                venda.criado_por,
                conn
            )

        conta_financeira_repository.criar_conta_venda(
            venda_id,
            f"Venda #{venda_id}",
            total,
            vencimento,
            venda.cliente_id,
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

# Cole no venda_service.py (confira se os imports abaixo já existem)
from decimal import Decimal
from db.connection import transaction
from repositories import (estoque_saldo_repository, estoque_movimentacao_repository,
    cliente_repository, venda_repository, venda_item_repository,
    produto_repository, conta_financeira_repository)
from enums.tipo_movimentacao_estoque import TipoMovimentacaoNoEstoque
from enums.status_conta_financeira import StatusDaContaFinanceira
from enums.movimentacao_status import MovimentacaoStatus


def somar_quantidades(pares):
    totais = {}
    for produto_id, quantidade in pares:
        totais[produto_id] = totais.get(produto_id, Decimal("0")) + Decimal(str(quantidade))
    return totais


def ajustar_estoque_venda(venda_id, produto_id, diferenca, usuario_email, conn):
    # diferenca > 0: vendeu mais, sai do estoque. diferenca < 0: volta ao estoque
    if diferenca > 0:
        if diferenca > estoque_saldo_repository.bloquear_saldo(produto_id, conn):
            raise ValueError(f"Estoque insuficiente para o produto {produto_id}.")
        saldo = estoque_saldo_repository.baixar_quantidade(produto_id, diferenca, conn)
        tipo = TipoMovimentacaoNoEstoque.SAIDA_VENDA
    else:
        saldo = estoque_saldo_repository.adicionar_quantidade(produto_id, -diferenca, conn)
        tipo = TipoMovimentacaoNoEstoque.ESTORNO_VENDA

    estoque_movimentacao_repository.registrar_movimentacao(
        produto_id, tipo.name, abs(diferenca), saldo, usuario_email,
        None, venda_id,  # ordem presumida: compra_id, venda_id
        f"Atualização da venda #{venda_id}", conn
    )


def atualizar_venda(venda, itens, vencimento, usuario_email=None):
    if not itens:
        raise ValueError("Adicione ao menos um item à venda.")
    if any(i.quantidade <= 0 or i.preco_unitario <= 0 for i in itens):
        raise ValueError("Quantidade e preço devem ser positivos.")

    total = sum(i.quantidade * i.preco_unitario for i in itens).quantize(Decimal("0.01"))
    usuario_email = usuario_email or venda.criado_por

    with transaction() as conn:
        atual = venda_repository.obter_por_id_com_bloqueio(venda.id, conn)
        if not atual:
            raise ValueError("Venda não encontrada.")
        if atual["status"] == MovimentacaoStatus.CANCELADA.name:
            raise ValueError("Não é possível atualizar uma venda cancelada.")

        conta = conta_financeira_repository.obter_por_venda_id(venda.id, conn)
        if conta["status"] != StatusDaContaFinanceira.ABERTA.name:
            raise ValueError("A conta financeira não está mais aberta.")

        if not cliente_repository.obter_ativo(venda.cliente_id, conn):
            raise ValueError("Cliente não encontrado ou inativo.")
        for item in itens:
            if not produto_repository.obter_ativo(item.produto_id, conn):
                raise ValueError(f"Produto {item.produto_id} não encontrado ou inativo.")

        antigos = venda_item_repository.listar_venda_itens_por_venda_id(venda.id, conn)
        antes = somar_quantidades((i["produto_id"], i["quantidade"]) for i in antigos)
        depois = somar_quantidades((i.produto_id, i.quantidade) for i in itens)

        for produto_id in sorted(antes.keys() | depois.keys()):
            diferenca = depois.get(produto_id, Decimal("0")) - antes.get(produto_id, Decimal("0"))
            if diferenca != 0:
                ajustar_estoque_venda(venda.id, produto_id, diferenca, usuario_email, conn)

        venda_item_repository.excluir_por_venda_id(venda.id, conn)
        for item in itens:
            custo = produto_repository.obter_custo_referencia(
                    str(item.produto_id)
                )
            venda_item_repository.inserir_item(
                venda.id, item.produto_id, item.quantidade, item.preco_unitario, custo, conn
            )

        venda_repository.atualizar(venda.id, venda.cliente_id, venda.observacao, total, conn)
        conta_financeira_repository.atualizar_por_venda_id(
            venda.id, total, conn
        )

    return venda.id


def obter_venda_por_id(id):
    with transaction() as conn:
        venda = venda_repository.obter_por_id_com_bloqueio(id, conn)
    return venda


def obter_itens_por_venda_id(venda_id):
    with transaction() as conn:
        return venda_item_repository.listar_venda_itens_por_venda_id(venda_id, conn)
