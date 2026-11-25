class Pagamento:
    def __init__(self):
        pass

    def calcular_valor_final(self, valor_base: float) -> float:
        return valor_base


class PagamentoDebito(Pagamento):
    def calcular_valor_final(self, valor_base: float) -> float:
        # Sem acréscimo de valor
        return valor_base


class PagamentoPix(Pagamento):
    def calcular_valor_final(self, valor_base: float) -> float:
        # Desconto de 5%
        return valor_base * 0.95


class PagamentoDinheiro(Pagamento):
    def calcular_valor_final(self, valor_base: float) -> float:
        # Desconto de 3%
        return valor_base * 0.97


class PagamentoCartao(Pagamento):
    def calcular_valor_final(self, valor_base: float) -> float:
        # Acréscimo de 5%
        return valor_base * 1.05