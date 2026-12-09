# Regras de negócio e integrações

## Cadastros
- SKU do produto é único; documento de cliente/fornecedor é único e obrigatório.
- Produto precisa de nome, SKU, preço de venda não negativo e estoque mínimo não negativo.
- Apenas clientes, fornecedores e produtos ativos podem participar de novas operações.
- Cadastros usados em transações não devem ser apagados fisicamente; devem ser inativados para preservar histórico.

## Compras
- Compra precisa de fornecedor ativo e pelo menos um item válido.
- Quantidade deve ser maior que zero; custo unitário não pode ser negativo.
- Ao confirmar: cria cabeçalho e itens, atualiza custo de referência, aumenta estoque, registra cada movimento e cria conta a pagar.
- Todas as etapas ocorrem em uma transação SQL: se qualquer etapa falhar, nada é confirmado.
- Ao cancelar uma conta, todas os processos do estoque são revertidos e conta da compra é cancelada, porém, caso o estoque seja menor do que a quantidade antes comprado, a ação não vai ser permitida.
- Só é possível cancelar a compra se a conta atrelada estiver em aberto.
- 
## Vendas
- Venda precisa de cliente ativo e pelo menos um item válido.
- Quantidade deve ser maior que zero; preço não pode ser negativo.
- O saldo de cada produto é bloqueado com `SELECT ... FOR UPDATE`, evitando duas vendas concorrentes consumirem o mesmo saldo.
- Se qualquer item não tiver saldo suficiente, a venda inteira é rejeitada.
- Ao confirmar: registra os preços e custos históricos, reduz estoque, cria movimentações e cria conta a receber.
- Ao cancelar uma venda, todas os processos do estoque são revertidos e conta da venda é cancelada.
- Só é possível cancelar a venda se a conta atrelada estiver em aberto.


## Estoque
- O saldo atual fica em `estoque_saldos`; cada alteração gera linha imutável em `estoque_movimentacoes`.
- Não deve haver estoque negativo.
- Compras geram `ENTRADA_COMPRA`; vendas geram `SAIDA_VENDA`.
- Ajustes manuais devem ser adicionados futuramente com justificativa e autorização.

## Financeiro
- Compras geram contas a pagar; vendas geram contas a receber.
- Pagamento/recebimento deve ser maior que zero e não pode ultrapassar o saldo em aberto.
- A conta é bloqueada durante a liquidação; o evento é registrado no histórico e o status muda para `PARCIAL` ou `PAGA`.
- Não excluir movimentações financeiras: correções devem ser feitas com estorno auditável.

## Itens
- Itens podem ser adicionados mesmo ao realizar a venda ou compra, o total e estoques vão ser atualizados normalmente
- É possível excluir itens, porém, só é possível se a conta atrelada a entidade estiver em aberto.
- Caso o item excluído seja o último, a compra ou venda é cancelada, consequentemente, a conta também.
