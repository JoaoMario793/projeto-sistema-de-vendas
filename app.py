import streamlit as st
from produto import Produto
from venda import Venda
from pagamento import PagamentoPix, PagamentoCartao, PagamentoDinheiro, PagamentoDebito

st.set_page_config(page_title="Sistema de Vendas", layout="centered")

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

# Topo discreto com total de vendas
col_info, col_metrica = st.columns([3, 1])
with col_info:
    st.markdown("### Caixa e Registro de Vendas")
    st.caption("Selecione os produtos, informe a quantidade e escolha a forma de pagamento.")
with col_metrica:
    st.metric("Vendas", Venda.get_total_vendas())

st.divider()

# Card de nova venda
with st.container(border=True):
    st.markdown("#### Nova Venda")

    opcoes_pagamento = {
        "PIX (5% desconto)": PagamentoPix,
        "Dinheiro (3% desconto)": PagamentoDinheiro,
        "Débito": PagamentoDebito,
        "Cartão (5% acréscimo)": PagamentoCartao,
    }

    mapa_produtos = {
        f"{p.descricao} — R$ {p.preco_unitario:.2f} (Estoque: {p.estoque})": p
        for p in st.session_state.produtos
    }

    produto_label = st.selectbox("Produto", list(mapa_produtos.keys()))

    col_qtd, col_pag = st.columns(2)
    with col_qtd:
        quantidade = st.number_input("Quantidade", min_value=1, value=1, step=1)
    with col_pag:
        forma_escolhida = st.selectbox("Forma de pagamento", list(opcoes_pagamento.keys()))

    if st.button("Adicionar ao carrinho", use_container_width=True):
        prod = mapa_produtos[produto_label]
        if quantidade > prod.estoque:
            st.error("Quantidade maior que o estoque disponível!")
        else:
            st.session_state.carrinho.append((prod, int(quantidade)))
            st.success(f"{quantidade}x {prod.descricao} adicionado.")

    if st.session_state.carrinho:
        st.markdown("---")
        st.markdown("**Itens adicionados**")
        total_bruto = 0.0
        for prod, qtd in st.session_state.carrinho:
            subtotal = prod.preco_unitario * qtd
            total_bruto += subtotal
            st.write(f"• **{qtd}x** {prod.descricao} — **R$ {subtotal:.2f}**")

        st.caption(f"Subtotal bruto: R$ {total_bruto:.2f} | Pagamento: {forma_escolhida}")

        col_fin, col_limp = st.columns([2, 1])
        with col_fin:
            if st.button("Finalizar venda", type="primary", use_container_width=True):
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

        with col_limp:
            if st.button("Limpar", use_container_width=True):
                st.session_state.carrinho = []
                st.rerun()

st.divider()

# Histórico de comprovantes
st.markdown("#### Comprovantes Emitidos")
if not st.session_state.vendas_realizadas:
    st.info("Nenhuma venda finalizada ainda.")
else:
    for comprovante in reversed(st.session_state.vendas_realizadas):
        with st.container(border=True):
            st.code(comprovante, language="text")
