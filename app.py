import streamlit as st
from produto import Produto
from venda import Venda
from pagamento import PagamentoPix, PagamentoCartao, PagamentoDinheiro, PagamentoDebito

st.set_page_config(page_title="Sistema de Vendas", layout="centered")
st.title("Sistema de Vendas (POO + Streamlit)")

# Inicializa os dados na sessão do Streamlit
if "produtos" not in st.session_state:
    st.session_state.produtos = [
        Produto(descricao="Mouse", preco_unitario=100.0, estoque=10),
        Produto(descricao="Pendrive", preco_unitario=50.0, estoque=10),
        Produto(descricao="Teclado", preco_unitario=150.0, estoque=8),
    ]

if "vendas_realizadas" not in st.session_state:
    st.session_state.vendas_realizadas = []

if "carrinho" not in st.session_state:
    st.session_state.carrinho = []

# Mostra o contador de vendas vindo direto do método estático da classe Venda
st.metric("Total de vendas no sistema", Venda.get_total_vendas())

st.divider()

# --- Nova Venda ---
st.subheader("Registrar Nova Venda")

opcoes_pagamento = {
    "PIX (5% desconto)": PagamentoPix,
    "Dinheiro (3% desconto)": PagamentoDinheiro,
    "Débito": PagamentoDebito,
    "Cartão (5% acréscimo)": PagamentoCartao,
}

forma_escolhida = st.selectbox("Forma de pagamento", list(opcoes_pagamento.keys()))

mapa_produtos = {
    f"{p.descricao} (R$ {p.preco_unitario:.2f} | Estoque: {p.estoque})": p
    for p in st.session_state.produtos
}
produto_label = st.selectbox("Produto", list(mapa_produtos.keys()))
quantidade = st.number_input("Quantidade", min_value=1, value=1, step=1)

if st.button("Adicionar item"):
    prod = mapa_produtos[produto_label]
    if quantidade > prod.estoque:
        st.error("Quantidade maior que o estoque disponível!")
    else:
        st.session_state.carrinho.append((prod, int(quantidade)))
        st.success(f"{quantidade}x {prod.descricao} adicionado à venda.")

if st.session_state.carrinho:
    st.write("**Itens na venda atual:**")
    for prod, qtd in st.session_state.carrinho:
        st.write(f"- {qtd}x {prod.descricao} — Subtotal base: R$ {prod.preco_unitario * qtd:.2f}")

    if st.button("Finalizar venda"):
        pagamento_obj = opcoes_pagamento[forma_escolhida]()
        nova_venda = Venda(pagamento=pagamento_obj)

        todos_ok = True
        for prod, qtd in st.session_state.carrinho:
            if not nova_venda.adicionar_item(prod, qtd):
                todos_ok = False
                st.error(f"Não foi possível adicionar {prod.descricao}.")
                break

        if todos_ok:
            st.session_state.vendas_realizadas.append(str(nova_venda))
            st.session_state.carrinho = []
            st.rerun()

st.divider()

# --- Histórico de Comprovantes ---
st.subheader("Comprovantes")
if not st.session_state.vendas_realizadas:
    st.info("Nenhuma venda finalizada ainda.")
else:
    for comprovante in reversed(st.session_state.vendas_realizadas):
        st.code(comprovante, language="text")
