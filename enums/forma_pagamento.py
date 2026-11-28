from enum import Enum

class FormaPagamento(Enum):
    PIX ="Pix"
    DINHEIRO = "Dinheiro"
    TRANFERENCIA ="Transferência"
    CARTAO = "Cartão"
    BOLETO = "Boleto"