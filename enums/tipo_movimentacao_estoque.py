from enum import Enum
class TipoMovimentacaoNoEstoque(Enum):
    ENTRADA_COMPRA = "Entrada por compra"
    SAIDA_VENDA = "Saida por venda"
    AJUSTE_SAIDA = "Saída por ajuste"
    AJUSTE_ENTRADA = "Entrada por ajuste"
    ESTORNO_COMPRA = "Estorno de compra"
    ESTORNO_VENDA = "Estorno de venda"