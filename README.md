# Distribuidora ERP

ERP acadêmico simplificado para uma distribuidora de bebidas, alinhado ao projeto prático de Sistemas de Informação e Tecnologias (UFAPE, 2026.2).

## Módulos
- Cadastros: produtos, categorias, fornecedores e clientes.
- Compras: registro de compra, itens, entrada no estoque e contas a pagar.
- Vendas: registro de venda, itens, baixa no estoque e contas a receber.
- Estoque: saldo por produto e histórico de movimentações.
- Financeiro: contas a pagar/receber e registro de pagamentos/recebimentos.
- Itens: adicionar e excluir itens das compras ou vendas.
## Arquitetura
- `Inicio.py` e `pages/`: interface Streamlit.
- `services/`: regras de negócio e transações entre módulos.
- `repositories/`: consultas SQL e persistência, separados por entidade.
- `entities/`: entidade usando dataclass
- `db/`: conexão e esquema PostgreSQL.

## Requisitos
Python 3.11+ recomendado. PostgreSQL hospedado no Supabase.

## Configuração
1. Crie um projeto PostgreSQL no Supabase.
2. Execute o arquivo `db/schema.sql` no SQL Editor do Supabase.
3. Crie um ambiente virtual e instale dependências:
   ```bash
   python -m venv .venv
   # Windows: .venv\\Scripts\\activate
   # Linux/macOS: source .venv/bin/activate
   pip install -r requirements.txt
   ```
4. Crie `.streamlit/secrets.toml` com os dados de conexão:
   ```toml
   [postgres]
   host = "db.SEUPROJETO.supabase.co"
   port = 5432
   dbname = "postgres"
   user = "postgres"
   password = "SUA_SENHA"
   sslmode = "require"
   ```
5. Rode `streamlit run app.py`.

## Autenticação Google
O PDF exige login Google. Configure os provedores OAuth em `.streamlit/secrets.toml` conforme a documentação de autenticação do Streamlit e do Google Cloud. Este scaffold mantém o módulo de autenticação separado e mostra aviso quando o OAuth não estiver configurado. Não publique secrets no GitHub.

## Regras principais
- Não é permitido comprar ou vender quantidades menores ou iguais a zero.
- Compra confirmada gera entrada de estoque e conta a pagar.
- Venda confirmada exige estoque suficiente, gera saída de estoque e conta a receber.
- Preço e custo são copiados para os itens da transação no momento da operação para preservar o histórico.
- Transações confirmadas não são apagadas; cancelamentos devem ser implementados como operações de estorno auditáveis.
- Estoque e financeiro são atualizados na mesma transação de banco de dados.
- Produto inativo não pode ser usado em novas compras/vendas.

## Escopo acadêmico
É uma base funcional para evolução, não um ERP fiscal/contábil de produção. Não emite NF-e, não calcula tributos, não integra bancos e não implementa regras fiscais específicas.
