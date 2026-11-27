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

col_esq, col_dir = st.columns([3, 1])
with col_esq:
    st.markdown("### Sistema de Vendas")
    st.caption("Gestão de produtos, vendas e relatórios com POO.")
with col_dir:
    st.metric("Total de vendas", Venda.get_total_vendas())

aba_venda, aba_prod, aba_alt, aba_rel = st.tabs([
    "Realizar Venda",
    "Cadastrar / Listar",
    "Alterar Produto",
    "Relatório de Vendas",
])

with aba_venda:
    with st.container(border=True):
        st.markdown("#### Nova Venda")

        opcoes_pagamento = {
            "PIX (5% desconto)": PagamentoPix,
            "Dinheiro (3% desconto)": PagamentoDinheiro,
            "Débito": PagamentoDebito,
            "Cartão (5% acréscimo)": PagamentoCartao,
        }

        if not st.session_state.produtos:
            st.warning("Nenhum produto cadastrado. Vá em Cadastrar / Listar primeiro.")
        else:
            mapa_produtos = {
                f"{p.descricao} — R$ {p.preco_unitario:.2f} (Estoque: {p.estoque})": p
                for p in st.session_state.produtos
            }

            produto_label = st.selectbox("Produto", list(mapa_produtos.keys()), key="venda_prod")

            col_qtd, col_pag = st.columns(2)
            with col_qtd:
                quantidade = st.number_input("Quantidade", min_value=1, value=1, step=1, key="venda_qtd")
            with col_pag:
                forma_escolhida = st.selectbox("Forma de pagamento", list(opcoes_pagamento.keys()), key="venda_pag")

            if st.button("Adicionar ao carrinho", use_container_width=True):
                prod = mapa_produtos[produto_label]
                if quantidade > prod.estoque:
                    st.error("Quantidade maior que o estoque disponível.")
                else:
                    st.session_state.carrinho.append((prod, int(quantidade)))
                    st.success(f"{int(quantidade)}x {prod.descricao} adicionado ao carrinho.")

            if st.session_state.carrinho:
                st.markdown("---")
                st.markdown("**Itens no carrinho**")
                total_bruto = 0.0
                for prod, qtd in st.session_state.carrinho:
                    subtotal = prod.preco_unitario * qtd
                    total_bruto += subtotal
                    st.write(f"• {qtd}x {prod.descricao} — R$ {subtotal:.2f}")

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
                            st.session_state.vendas_realizadas.append(nova_venda)
                            st.session_state.carrinho = []
                            st.rerun()

                with col_limp:
                    if st.button("Limpar carrinho", use_container_width=True):
                        st.session_state.carrinho = []
                        st.rerun()

with aba_prod:
    with st.container(border=True):
        st.markdown("#### Cadastrar Produto")
        with st.form("form_cadastrar_produto", clear_on_submit=True):
            descricao = st.text_input("Descrição do produto")
            col_p, col_e = st.columns(2)
            with col_p:
                preco = st.number_input("Preço unitário (R$)", min_value=0.01, value=10.0, step=0.5, format="%.2f")
            with col_e:
                estoque = st.number_input("Estoque inicial", min_value=0, value=1, step=1)

            if st.form_submit_button("Cadastrar produto", type="primary", use_container_width=True):
                if not descricao.strip():
                    st.error("Informe a descrição do produto.")
                else:
                    novo_produto = Produto(
                        descricao=descricao.strip(),
                        preco_unitario=float(preco),
                        estoque=int(estoque),
                    )
                    st.session_state.produtos.append(novo_produto)
                    st.success(f"Produto '{novo_produto.descricao}' cadastrado.")
                    st.rerun()

    st.markdown("#### Listar Produtos")
    if not st.session_state.produtos:
        st.info("Nenhum produto cadastrado.")
    else:
        for idx, p in enumerate(st.session_state.produtos, start=1):
            with st.container(border=True):
                st.write(f"**{idx}. {p.descricao}** — R$ {p.preco_unitario:.2f} | Estoque: {p.estoque}")

with aba_alt:
    with st.container(border=True):
        st.markdown("#### Alterar Produto")
        if not st.session_state.produtos:
            st.info("Nenhum produto disponível para alterar.")
        else:
            opcoes_prod = {
                f"{i + 1}. {p.descricao} (R$ {p.preco_unitario:.2f} | Est: {p.estoque})": p
                for i, p in enumerate(st.session_state.produtos)
            }
            escolha_alt = st.selectbox("Selecione o produto", list(opcoes_prod.keys()), key="alt_select")
            prod_alt = opcoes_prod[escolha_alt]

            nova_desc = st.text_input("Nova descrição", value=prod_alt.descricao, key="alt_desc")
            col_np, col_ne = st.columns(2)
            with col_np:
                novo_preco = st.number_input(
                    "Novo preço unitário (R$)",
                    min_value=0.01,
                    value=float(prod_alt.preco_unitario),
                    step=0.5,
                    format="%.2f",
                    key="alt_preco",
                )
            with col_ne:
                novo_estoque = st.number_input(
                    "Novo estoque",
                    min_value=0,
                    value=int(prod_alt.estoque),
                    step=1,
                    key="alt_estoque",
                )

            if st.button("Salvar alterações", type="primary", use_container_width=True):
                if not nova_desc.strip():
                    st.error("A descrição não pode ficar vazia.")
                else:
                    prod_alt.descricao = nova_desc.strip()
                    prod_alt.preco_unitario = float(novo_preco)
                    prod_alt.estoque = int(novo_estoque)
                    st.success("Produto atualizado.")
                    st.rerun()

with aba_rel:
    st.markdown("#### Relatório de Vendas")
    if not st.session_state.vendas_realizadas:
        st.info("Nenhuma venda realizada até o momento.")
    else:
        total_faturado = sum(v.calcular_valor_total() for v in st.session_state.vendas_realizadas)
        c1, c2 = st.columns(2)
        with c1:
            st.metric("Quantidade de vendas", len(st.session_state.vendas_realizadas))
        with c2:
            st.metric("Total faturado", f"R$ {total_faturado:.2f}")

        for idx, venda_obj in enumerate(reversed(st.session_state.vendas_realizadas), start=1):
            with st.container(border=True):
                st.caption(f"Venda #{idx}")
                st.code(str(venda_obj), language="text")
