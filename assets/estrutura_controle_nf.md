# Estrutura do Sistema de Controle de Notas Fiscais

## Modelo de Dados

### Secretaria
Secretarias municipais

| Campo | Tipo | Obrigatório | Descrição |
|-------|------|-------------|------------|
| nome | texto | Sim | Nome completo da secretaria |
| sigla | texto | Sim | Sigla da secretaria (ex: SEMAD) |
| responsavel | texto | Não | Nome do secretário responsável |
| telefone | texto | Não | Telefone de contato |
| email | texto | Não | E-mail institucional |
| ativa | booleano | Não | Se a secretaria está ativa |

### Servidor
Servidores públicos municipais

| Campo | Tipo | Obrigatório | Descrição |
|-------|------|-------------|------------|
| nome | texto | Sim | Nome completo do servidor |
| matricula | texto | Sim | Número da matrícula funcional |
| cargo | texto | Sim | Cargo do servidor |
| secretaria_id | referência | Não | Secretaria onde está lotado |
| email | texto | Não | E-mail institucional |
| telefone | texto | Não | Telefone de contato |
| ativo | booleano | Não | Se o servidor está ativo |

### Fornecedor
Fornecedores cadastrados

| Campo | Tipo | Obrigatório | Descrição |
|-------|------|-------------|------------|
| razao_social | texto | Sim | Razão social da empresa |
| nome_fantasia | texto | Não | Nome fantasia |
| cnpj | texto | Sim | CNPJ do fornecedor |
| inscricao_estadual | texto | Não | Inscrição estadual |
| endereco | texto | Não | Endereço completo |
| cidade | texto | Não | Cidade |
| uf | texto | Não | Estado (UF) |
| cep | texto | Não | CEP |
| telefone | texto | Não | Telefone de contato |
| email | texto | Não | E-mail de contato |
| banco | texto | Não | Banco para pagamento |
| agencia | texto | Não | Agência bancária |
| conta | texto | Não | Conta bancária |
| ativo | booleano | Não | Se o fornecedor está ativo |

### Empenho
Empenhos orçamentários

| Campo | Tipo | Obrigatório | Descrição |
|-------|------|-------------|------------|
| numero | texto | Sim | Número do empenho |
| ano | número | Sim | Ano do empenho |
| data_emissao | data | Não | Data de emissão |
| fornecedor_id | referência | Sim | Fornecedor vinculado |
| secretaria_id | referência | Não | Secretaria solicitante |
| valor_total | número | Sim | Valor total do empenho |
| valor_utilizado | número | Não | Valor já utilizado |
| dotacao_orcamentaria | texto | Não | Dotação orçamentária |
| elemento_despesa | texto | Não | Elemento de despesa |
| fonte_recurso | texto | Não | Fonte de recurso |
| objeto | texto | Não | Objeto/descrição |
| tipo | lista | Não | Tipo: ordinario, estimativo, global |
| status | lista | Não | Status: ativo, anulado, encerrado |

### Nota Fiscal
Notas fiscais e documentos

| Campo | Tipo | Obrigatório | Descrição |
|-------|------|-------------|------------|
| numero | texto | Sim | Número da nota fiscal |
| serie | texto | Não | Série da nota fiscal |
| tipo | lista | Sim | Tipo: nf_servico, nf_produto, nf_eletronica, fatura, recibo |
| data_emissao | data | Sim | Data de emissão |
| data_recebimento | data | Não | Data de recebimento |
| fornecedor_id | referência | Sim | Fornecedor |
| empenho_id | referência | Não | Empenho vinculado |
| secretaria_atual_id | referência | Não | Secretaria atual |
| secretaria_origem_id | referência | Não | Secretaria de origem |
| valor | número | Sim | Valor da nota fiscal |
| descricao | texto | Não | Descrição dos produtos/serviços |
| status | lista | Não | Status: recebida, em_analise, liquidada, aguardando_pagamento, paga, devolvida, cancelada |
| data_liquidacao | data | Não | Data da liquidação |
| data_pagamento | data | Não | Data do pagamento |
| observacoes | texto | Não | Observações gerais |

### Movimentação
Histórico de tramitação das NFs

| Campo | Tipo | Obrigatório | Descrição |
|-------|------|-------------|------------|
| nota_fiscal_id | referência | Sim | Nota fiscal |
| data_movimentacao | data/hora | Não | Data e hora da movimentação |
| secretaria_origem_id | referência | Não | Secretaria de origem |
| secretaria_destino_id | referência | Não | Secretaria de destino |
| servidor_id | referência | Não | Servidor responsável |
| tipo_movimentacao | lista | Sim | Tipo: recebimento, encaminhamento, devolucao, liquidacao, pagamento |
| status_anterior | texto | Não | Status anterior da NF |
| status_novo | texto | Não | Novo status da NF |
| observacao | texto | Não | Observações |

