from decimal import Decimal
from datetime import date, timedelta
from db.connection import transaction
from repositories import estoque_saldo_repository, estoque_movimentacao_repository, fornecedor_repository, compra_repository,compra_item_repository, produto_repository, conta_financeira_repository
from enums.tipo_movimentacao_estoque import TipoMovimentacaoNoEstoque 
from enums.status_conta_financeira import StatusDaContaFinanceira 
from enums.movimentacao_status import MovimentacaoStatus  

def validar_itens(itens):
    if not itens:
        raise ValueError("Adicione ao menos um item à compra.")

    for item in itens:
        if not item.quantidade.is_finite() or item.quantidade <= 0:
            raise ValueError("A quantidade deve ser positiva.")

        if not item.custo_unitario.is_finite() or item.custo_unitario <= 0:
            raise ValueError("O custo unitário deve ser positivo.")

def calcular_total(itens):
    total = sum(
        item.quantidade * item.custo_unitario
        for item in itens
    ).quantize(Decimal("0.01"))

    if total <= 0:
        raise ValueError("O total da compra deve ser maior que zero.")

    return total

def registrar_item_compra(compra_id, item, usuario_email, conn):
    produto_id = item.produto_id
    quantidade = item.quantidade
    custo = item.custo_unitario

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


def registrar_compra(compra, itens,vencimento=None
):
    validar_itens(itens)
    total = calcular_total(itens)

    vencimento = vencimento or date.today() + timedelta(days=30)

    with transaction() as conn:

        if not fornecedor_repository.obter_ativo(compra.fornecedor_id, conn):
            raise ValueError("Fornecedor não encontrado ou inativo.")

        compra_id = compra_repository.inserir(
            compra.fornecedor_id,
            compra.numero_documento,
            compra.observacao,
            total,
            compra.criado_por,
            conn
        )

        for item in itens:
            registrar_item_compra(
                compra_id, item, compra.criado_por, conn
            )

        conta_financeira_repository.criar_conta_compra(
            compra_id,
            f"Compra #{compra_id}",
            total,
            vencimento,
            compra.fornecedor_id,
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

def somar_quantidades(pares):
    totais = {}
    for produto_id, quantidade in pares:
        totais[produto_id] = totais.get(produto_id, Decimal("0")) + Decimal(str(quantidade))
    return totais


def ajustar_estoque(compra_id, produto_id, diferenca, usuario_email, conn):
    if diferenca > 0:
        saldo = estoque_saldo_repository.adicionar_quantidade(produto_id, diferenca, conn)
        tipo = TipoMovimentacaoNoEstoque.ENTRADA_COMPRA
    else:
        if -diferenca > estoque_saldo_repository.bloquear_saldo(produto_id, conn):
            raise ValueError(f"Estoque insuficiente para reduzir o produto {produto_id}.")
        saldo = estoque_saldo_repository.baixar_quantidade(produto_id, -diferenca, conn)
        tipo = TipoMovimentacaoNoEstoque.ESTORNO_COMPRA

    estoque_movimentacao_repository.registrar_movimentacao(
        produto_id,
        tipo.name,
        abs(diferenca),
        saldo,
        usuario_email,
        compra_id,
        None,
        f"Atualização da compra #{compra_id}",
        conn
    )


def atualizar_compra(compra, itens, vencimento, usuario_email=None):
    validar_itens(itens)
    total = calcular_total(itens)
    usuario_email = usuario_email or compra.criado_por

    with transaction() as conn:
        compra_atual = compra_repository.obter_por_id_com_bloqueio(compra.id, conn)

        if not compra_atual:
            raise ValueError("Compra não encontrada.")

        if compra_atual["status"] == MovimentacaoStatus.CANCELADA.name:
            raise ValueError("Não é possível atualizar uma compra cancelada.")

        validar_conta_financeira(compra.id, conn)

        if not fornecedor_repository.obter_ativo(compra.fornecedor_id, conn):
            raise ValueError("Fornecedor não encontrado ou inativo.")

        for item in itens:
            if not produto_repository.obter_ativo(item.produto_id, conn):
                raise ValueError(f"Produto {item.produto_id} não encontrado ou inativo.")

        itens_antigos = compra_item_repository.listar_compra_itens_por_compra_id(compra.id, conn)

        antes = somar_quantidades((i["produto_id"], i["quantidade"]) for i in itens_antigos)
        depois = somar_quantidades((i.produto_id, i.quantidade) for i in itens)

        for produto_id in sorted(antes.keys() | depois.keys()):
            diferenca = depois.get(produto_id, Decimal("0")) - antes.get(produto_id, Decimal("0"))
            if diferenca != 0:
                ajustar_estoque(compra.id, produto_id, diferenca, usuario_email, conn)

        compra_item_repository.excluir_por_compra_id(compra.id, conn)

        custos_antigos = {
            (i["produto_id"], Decimal(str(i["custo_unitario"]))) for i in itens_antigos
        }

        for item in itens:
            compra_item_repository.inserir_item(
                compra.id, item.produto_id, item.quantidade, item.custo_unitario, conn
            )
            if (item.produto_id, item.custo_unitario) not in custos_antigos:
                produto_repository.atualizar_custo(item.custo_unitario, item.produto_id, conn)

        compra_repository.atualizar(
            compra.id,
            compra.fornecedor_id,
            compra.numero_documento,
            compra.observacao,
            total,
            conn
        )
                
        conta_financeira_repository.atualizar_por_compra_id(compra.id, total, conn)

    return compra.id


def obter_compra_por_id(id):
    with transaction() as conn:
        compra = dict(compra_repository.obter_por_id_com_bloqueio(id, conn))
    return compra


def obter_itens_por_compra_id(compra_id):
    with transaction() as conn:
        return compra_item_repository.listar_compra_itens_por_compra_id(compra_id, conn)