from enum import Enum
class TipoMovimentacaoNoEstoque(Enum):
    ENTRADA_COMPRA = "Compra por entrada"
    SAIDA_VENDA = "Saida por venda"
    AJUSTE_SAIDA = "Saída por ajuste"
    AJUSTE_ENTRADA = "Entrada por ajuste"
    ESTORNO_COMPRA = "Compra de estorno"
    ESTORNO_VENDA = "Venda de estorno"