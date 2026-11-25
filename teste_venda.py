from produto import Produto
from venda import Venda
from pagamento import PagamentoPix

produto1 = Produto(descricao="mouse", preco_unitario=100, estoque=10)
produto2 = Produto(descricao="pendrive", preco_unitario=50, estoque=10)

# Instância de venda
venda1 = Venda(pagamento=PagamentoPix())
venda1.adicionar_item(produto=produto1, quantidade=1)
venda1.adicionar_item(produto=produto2, quantidade=2)

print(venda1)
print("Total de vendas:", Venda.get_total_vendas())