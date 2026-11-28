from enum import Enum
class TipoMovimentacaoNoEstoque(Enum):
    ENTRADA_COMPRA = "Compra por entrada"
    SAIDA_VENDA = "Saida por venda"
    AJUSTE_ENTRADA= "Ajuste de entrada"
    AJUSTE_SAIDA = "Saída de ajuste"
    ESTORNO_COMPRA = "Compra de estorno"
    ESTORNO_VENDA = "Venda de estorno"