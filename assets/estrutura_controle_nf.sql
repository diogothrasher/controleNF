-- Estrutura SQL para LibreOffice Base / MySQL / PostgreSQL

CREATE TABLE secretaria (
  id VARCHAR(50) PRIMARY KEY,
  created_date DATETIME,
  updated_date DATETIME,
  nome VARCHAR(255) NOT NULL,
  sigla VARCHAR(255) NOT NULL,
  responsavel VARCHAR(255),
  telefone VARCHAR(255),
  email VARCHAR(255),
  ativa BOOLEAN
);

CREATE TABLE servidor (
  id VARCHAR(50) PRIMARY KEY,
  created_date DATETIME,
  updated_date DATETIME,
  nome VARCHAR(255) NOT NULL,
  matricula VARCHAR(255) NOT NULL,
  cargo VARCHAR(255) NOT NULL,
  secretaria_id VARCHAR(50),
  email VARCHAR(255),
  telefone VARCHAR(255),
  ativo BOOLEAN
);

CREATE TABLE fornecedor (
  id VARCHAR(50) PRIMARY KEY,
  created_date DATETIME,
  updated_date DATETIME,
  razao_social VARCHAR(255) NOT NULL,
  nome_fantasia VARCHAR(255),
  cnpj VARCHAR(255) NOT NULL,
  inscricao_estadual VARCHAR(255),
  endereco VARCHAR(255),
  cidade VARCHAR(255),
  uf VARCHAR(255),
  cep VARCHAR(255),
  telefone VARCHAR(255),
  email VARCHAR(255),
  banco VARCHAR(255),
  agencia VARCHAR(255),
  conta VARCHAR(255),
  ativo BOOLEAN
);

CREATE TABLE empenho (
  id VARCHAR(50) PRIMARY KEY,
  created_date DATETIME,
  updated_date DATETIME,
  numero VARCHAR(255) NOT NULL,
  ano DECIMAL(15,2) NOT NULL,
  data_emissao DATE,
  fornecedor_id VARCHAR(50) NOT NULL,
  secretaria_id VARCHAR(50),
  valor_total DECIMAL(15,2) NOT NULL,
  valor_utilizado DECIMAL(15,2),
  dotacao_orcamentaria VARCHAR(255),
  elemento_despesa VARCHAR(255),
  fonte_recurso VARCHAR(255),
  objeto VARCHAR(255),
  tipo VARCHAR(50),
  status VARCHAR(50)
);

CREATE TABLE nota_fiscal (
  id VARCHAR(50) PRIMARY KEY,
  created_date DATETIME,
  updated_date DATETIME,
  numero VARCHAR(255) NOT NULL,
  serie VARCHAR(255),
  tipo VARCHAR(50) NOT NULL,
  data_emissao DATE NOT NULL,
  data_recebimento DATE,
  fornecedor_id VARCHAR(50) NOT NULL,
  empenho_id VARCHAR(50),
  secretaria_atual_id VARCHAR(50),
  secretaria_origem_id VARCHAR(50),
  valor DECIMAL(15,2) NOT NULL,
  descricao VARCHAR(255),
  status VARCHAR(50),
  data_liquidacao DATE,
  data_pagamento DATE,
  observacoes VARCHAR(255)
);

CREATE TABLE movimentacao (
  id VARCHAR(50) PRIMARY KEY,
  created_date DATETIME,
  updated_date DATETIME,
  nota_fiscal_id VARCHAR(50) NOT NULL,
  data_movimentacao DATETIME,
  secretaria_origem_id VARCHAR(50),
  secretaria_destino_id VARCHAR(50),
  servidor_id VARCHAR(50),
  tipo_movimentacao VARCHAR(50) NOT NULL,
  status_anterior VARCHAR(255),
  status_novo VARCHAR(255),
  observacao VARCHAR(255)
);

