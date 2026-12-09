CREATE EXTENSION IF NOT EXISTS pgcrypto;

CREATE TABLE IF NOT EXISTS usuarios (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    nome VARCHAR(150) NOT NULL,
    email VARCHAR(255) NOT NULL UNIQUE,
    ativo BOOLEAN NOT NULL DEFAULT TRUE,
    criado_em TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS fornecedores (
    id BIGSERIAL PRIMARY KEY,
    razao_social TEXT NOT NULL,
    nome_fantasia TEXT,
    documento TEXT UNIQUE,
    telefone TEXT,
    email TEXT,
    ativo BOOLEAN NOT NULL DEFAULT TRUE,
    criado_em TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS clientes (
    id BIGSERIAL PRIMARY KEY,
    nome TEXT NOT NULL,
    tipo TEXT NOT NULL DEFAULT 'PJ' CHECK (tipo IN ('PF','PJ')),
    documento TEXT UNIQUE,
    telefone TEXT,
    email TEXT,
    endereco TEXT,
    ativo BOOLEAN NOT NULL DEFAULT TRUE,
    criado_em TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS categorias (
    id BIGSERIAL PRIMARY KEY,
    nome TEXT NOT NULL UNIQUE,
    descricao TEXT,
    ativo BOOLEAN NOT NULL DEFAULT TRUE
);

CREATE TABLE IF NOT EXISTS produtos (
    id BIGSERIAL PRIMARY KEY,
    sku TEXT NOT NULL UNIQUE,
    nome TEXT NOT NULL,
    categoria_id BIGINT REFERENCES categorias(id),
    unidade TEXT NOT NULL DEFAULT 'UN' CHECK (unidade IN ('UN','CX','FD','L')),
    volume_ml INTEGER CHECK (volume_ml IS NULL OR volume_ml > 0),
    custo_referencia NUMERIC(12,2) NOT NULL DEFAULT 0 CHECK (custo_referencia >= 0),
    preco_venda NUMERIC(12,2) NOT NULL CHECK (preco_venda >= 0),
    estoque_minimo NUMERIC(12,3) NOT NULL DEFAULT 0 CHECK (estoque_minimo >= 0),
    ativo BOOLEAN NOT NULL DEFAULT TRUE,
    criado_em TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS compras (
    id BIGSERIAL PRIMARY KEY,
    fornecedor_id BIGINT NOT NULL REFERENCES fornecedores(id),
    numero_documento TEXT,
    status TEXT NOT NULL DEFAULT 'CONFIRMADA' CHECK (status IN ('CONFIRMADA','CANCELADA')),
    data_compra TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    observacao TEXT,
    total NUMERIC(14,2) NOT NULL DEFAULT 0 CHECK (total >= 0),
    criado_por TEXT,
    criado_em TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS compra_itens (
    id BIGSERIAL PRIMARY KEY,
    compra_id BIGINT NOT NULL REFERENCES compras(id),
    produto_id BIGINT NOT NULL REFERENCES produtos(id),
    quantidade NUMERIC(12,3) NOT NULL CHECK (quantidade > 0),
    custo_unitario NUMERIC(12,2) NOT NULL CHECK (custo_unitario >= 0),
    subtotal NUMERIC(14,2) GENERATED ALWAYS AS (ROUND(quantidade * custo_unitario, 2)) STORED
);

CREATE TABLE IF NOT EXISTS vendas (
    id BIGSERIAL PRIMARY KEY,
    cliente_id BIGINT NOT NULL REFERENCES clientes(id),
    status TEXT NOT NULL DEFAULT 'CONFIRMADA' CHECK (status IN ('CONFIRMADA','CANCELADA')),
    data_venda TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    observacao TEXT,
    total NUMERIC(14,2) NOT NULL DEFAULT 0 CHECK (total >= 0),
    criado_por TEXT,
    criado_em TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS venda_itens (
    id BIGSERIAL PRIMARY KEY,
    venda_id BIGINT NOT NULL REFERENCES vendas(id),
    produto_id BIGINT NOT NULL REFERENCES produtos(id),
    quantidade NUMERIC(12,3) NOT NULL CHECK (quantidade > 0),
    preco_unitario NUMERIC(12,2) NOT NULL CHECK (preco_unitario >= 0),
    custo_unitario_snapshot NUMERIC(12,2) NOT NULL DEFAULT 0 CHECK (custo_unitario_snapshot >= 0),
    subtotal NUMERIC(14,2) GENERATED ALWAYS AS (ROUND(quantidade * preco_unitario, 2)) STORED
);

CREATE TABLE IF NOT EXISTS estoque_saldos (
    produto_id BIGINT PRIMARY KEY REFERENCES produtos(id),
    quantidade NUMERIC(14,3) NOT NULL DEFAULT 0 CHECK (quantidade >= 0),
    atualizado_em TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS estoque_movimentacoes (
    id BIGSERIAL PRIMARY KEY,
    produto_id BIGINT NOT NULL REFERENCES produtos(id),
    tipo TEXT NOT NULL CHECK (tipo IN ('ENTRADA_COMPRA','SAIDA_VENDA','AJUSTE_ENTRADA','AJUSTE_SAIDA','ESTORNO_COMPRA','ESTORNO_VENDA')),
    quantidade NUMERIC(14,3) NOT NULL CHECK (quantidade > 0),
    saldo_apos NUMERIC(14,3) NOT NULL CHECK (saldo_apos >= 0),
    compra_id BIGINT REFERENCES compras(id),
    venda_id BIGINT REFERENCES vendas(id),
    observacao TEXT,
    ocorrido_em TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    usuario_email TEXT
);

CREATE TABLE IF NOT EXISTS contas_financeiras (
    id BIGSERIAL PRIMARY KEY,
    tipo TEXT NOT NULL CHECK (tipo IN ('PAGAR','RECEBER')),
    origem TEXT NOT NULL CHECK (origem IN ('COMPRA','VENDA','MANUAL')),
    compra_id BIGINT REFERENCES compras(id),
    venda_id BIGINT REFERENCES vendas(id),
    descricao TEXT NOT NULL,
    contraparte TEXT,
    valor_original NUMERIC(14,2) NOT NULL CHECK (valor_original >= 0),
    valor_pago NUMERIC(14,2) NOT NULL DEFAULT 0 CHECK (valor_pago >= 0),
    vencimento DATE NOT NULL,
    status TEXT NOT NULL DEFAULT 'ABERTA' CHECK (status IN ('ABERTA','PARCIAL','PAGA','CANCELADA')),
    criado_em TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CHECK (valor_pago <= valor_original)
);

CREATE TABLE IF NOT EXISTS financeiro_movimentacoes (
    id BIGSERIAL PRIMARY KEY,
    conta_id BIGINT NOT NULL REFERENCES contas_financeiras(id),
    tipo TEXT NOT NULL CHECK (tipo IN ('PAGAMENTO','RECEBIMENTO','ESTORNO')),
    valor NUMERIC(14,2) NOT NULL CHECK (valor > 0),
    forma TEXT NOT NULL DEFAULT 'PIX',
    observacao TEXT,
    ocorrido_em TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    usuario_email TEXT
);

CREATE INDEX IF NOT EXISTS idx_compras_data ON compras(data_compra);
CREATE INDEX IF NOT EXISTS idx_vendas_data ON vendas(data_venda);
CREATE INDEX IF NOT EXISTS idx_estoque_mov_produto_data ON estoque_movimentacoes(produto_id, ocorrido_em);
CREATE INDEX IF NOT EXISTS idx_contas_status_vencimento ON contas_financeiras(status, vencimento);
CREATE INDEX IF NOT EXISTS idx_fin_mov_data ON financeiro_movimentacoes(ocorrido_em);
