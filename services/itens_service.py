from db.connection import transaction
from repositories import compra_repository, venda_repository, compra_item_repository, venda_item_repository, produto_repository, estoque_movimentacao_repository, estoque_saldo_repository, conta_financeira_repository
from enums.tipo_movimentacao_estoque import TipoMovimentacaoNoEstoque
from enums.status_conta_financeira import StatusDaContaFinanceira
from enums.movimentacao_status import MovimentacaoStatus
from entities.compra_item import CompraItem
from entities.venda_item import VendaItem
from decimal import Decimal

def listar_vendas_abertas():
    return venda_repository.listar_vendas_confirmadas_e_em_aberto()

def listar_compras_abertas():
    return compra_repository.listar_compras_confirmadas_e_em_aberto()

def listar_itens_compra():
    return compra_item_repository.listar()

def listar_itens_venda():
    return venda_item_repository.listar()

def listar_produtos_ativos():
    return produto_repository.listar_ativos()

def preparar_item_compra(compra_item):
    if compra_item.quantidade <= 0:
        raise ValueError("Quantidade deve ser maior que zero")
    
    if compra_item.custo_unitario <= 0:
            raise ValueError("Custo unitário deve ser maior que zero")
    
    produto = produto_repository.obter_ativo(compra_item.produto_id)
    
    if(not produto):
        raise ValueError("Produto não existe ou não está ativo")
    
    total = Decimal(compra_item.quantidade) * Decimal(compra_item.custo_unitario)
    
    return total

def preparar_item_venda(venda_item: VendaItem, conn):
    if venda_item.quantidade <= 0:
        raise ValueError("Quantidade deve ser maior que zero")
    
    if venda_item.preco_unitario <= 0:
            raise ValueError("Custo unitário deve ser maior que zero")
    
    produto = produto_repository.obter_ativo(venda_item.produto_id, conn)
    
    if(not produto):
        raise ValueError("Produto não existe ou não está ativo")
    
    saldo = Decimal(str(estoque_saldo_repository.bloquear_saldo(venda_item.produto_id, conn)))
    
    if saldo < venda_item.quantidade:
        raise ValueError(
            f"Estoque insuficiente para o produto {venda_item.produto_id}. "
                    f"Disponível: {saldo}; "
                    f"solicitado: {venda_item.quantidade}."
                )
    
    total = Decimal(venda_item.quantidade) * Decimal(venda_item.preco_unitario)
    
    return total 

def adicionar_item_a_compra(compra_item: CompraItem, usuario_email):
    total = preparar_item_compra(compra_item)
    
    with transaction() as conn:
    
        compra_item_repository.inserir_item(compra_item.compra_id, compra_item.produto_id, compra_item.quantidade, compra_item.custo_unitario, conn)
        saldo = estoque_saldo_repository.adicionar_quantidade(compra_item.produto_id, compra_item.quantidade, conn)
        estoque_movimentacao_repository.registrar_movimentacao(compra_item.produto_id,
                                                            TipoMovimentacaoNoEstoque.ENTRADA_COMPRA.name,
                                                            compra_item.quantidade,
                                                            saldo,
                                                            usuario_email,
                                                            compra_item.compra_id,
                                                            None, 
                                                            f"Adição a compra {compra_item.compra_id}", 
                                                            conn)
        
        compra = compra_repository.obter_por_id_com_bloqueio(compra_item.compra_id, conn)
        novo_total = Decimal(total) + Decimal(compra["total"])
        compra_repository.atualizar_total(compra_item.compra_id, novo_total, conn)
        
def adicionar_item_a_venda(venda_item: VendaItem, usuario_email):
    with transaction() as conn:
        total = preparar_item_venda(venda_item, conn)
        venda_item_repository.inserir_item(venda_item.venda_id, venda_item.produto_id, venda_item.quantidade, venda_item.preco_unitario, venda_item.custo_unitario, conn)
        saldo = estoque_saldo_repository.baixar_quantidade(venda_item.produto_id, venda_item.quantidade, conn)
        estoque_movimentacao_repository.registrar_movimentacao(venda_item.produto_id,
                                                            TipoMovimentacaoNoEstoque.SAIDA_VENDA.name,
                                                            venda_item.quantidade,
                                                            saldo,
                                                            usuario_email,
                                                            None,
                                                            venda_item.venda_id, 
                                                            f"Adição a venda {venda_item.venda_id}", 
                                                            conn)
        
        venda = venda_repository.obter_por_id_com_bloqueio(venda_item.venda_id, conn)
        novo_total = total + Decimal(venda["total"])
        venda_repository.atualizar_total(venda_item.venda_id, novo_total, conn)
    
def excluir_item_compra(item_compra_id, usuario_email):
    with transaction() as conn:
        item_compra = compra_item_repository.obter_por_id(item_compra_id, conn)
        compra = compra_repository.obter_por_id_com_bloqueio(item_compra["compra_id"], conn)
        conta = conta_financeira_repository.obter_por_compra_id(compra["id"], conn)
        
        if(conta["status"] != StatusDaContaFinanceira.ABERTA.name):
            raise ValueError("Conta já foi cancelada, paga completa ou parcialmente")
        
        produto_id = item_compra["produto_id"]
        quantidade = item_compra["quantidade"]
        compra_id = item_compra["compra_id"]
        
        estoque = estoque_saldo_repository.bloquear_saldo(produto_id, conn)
        
        if(estoque < item_compra["quantidade"]):
            raise ValueError("Estoque é menor do que quantidade já comprada")
        
        saldo_apos = estoque_saldo_repository.baixar_quantidade(produto_id, quantidade, conn)
        estoque_movimentacao_repository.registrar_movimentacao(produto_id, TipoMovimentacaoNoEstoque.AJUSTE_SAIDA.name, quantidade, saldo_apos, usuario_email, compra_id, None, None, conn)
        
        novo_total = Decimal(compra["total"]) - (Decimal(item_compra["quantidade"]) * Decimal(item_compra["custo_unitario"]))
        compra_repository.atualizar_total(compra_id, novo_total, conn)

        #Se o novo total for zero, significa que não tem itens nessa compra
        if novo_total == Decimal('0'):
            compra_repository.atualizar_status(compra_id, MovimentacaoStatus.CANCELADA.name, conn)
            conta_financeira_repository.atualizar_status_tipo_compra(compra_id, StatusDaContaFinanceira.CANCELADA.name, conn)
        
        compra_item_repository.excluir(item_compra["id"], conn)
        
def excluir_item_venda(item_venda_id, usuario_email):
    with transaction() as conn:
        item_venda = venda_item_repository.obter_por_id(item_venda_id, conn)
        venda = venda_repository.obter_por_id_com_bloqueio(item_venda["venda_id"], conn)
        conta = conta_financeira_repository.obter_por_venda_id(venda["id"], conn)
        
        if(conta["status"] != StatusDaContaFinanceira.ABERTA.name):
            raise ValueError("Conta já foi cancelada, paga completa ou parcialmente")
        
        produto_id = item_venda["produto_id"]
        quantidade = item_venda["quantidade"]
        venda_id = item_venda["venda_id"]
                
        saldo_apos = estoque_saldo_repository.adicionar_quantidade(produto_id, quantidade, conn)
        estoque_movimentacao_repository.registrar_movimentacao(produto_id, TipoMovimentacaoNoEstoque.AJUSTE_ENTRADA.name, quantidade, saldo_apos, usuario_email, None, venda_id, f"Estorno da venda {venda_id}", conn)
        
        novo_total = Decimal(venda["total"]) - (Decimal(item_venda["quantidade"]) * Decimal(item_venda["preco_unitario"]))
        venda_repository.atualizar_total(venda_id, novo_total, conn)

        #Se o novo total for zero, significa que não tem itens nessa venda
        if novo_total == Decimal('0'):
            venda_repository.atualizar_status(venda_id, MovimentacaoStatus.CANCELADA.name, conn)
            conta_financeira_repository.atualizar_status_tipo_venda(venda_id, StatusDaContaFinanceira.CANCELADA.name, conn)
        
        venda_item_repository.excluir(item_venda["id"], conn)
        