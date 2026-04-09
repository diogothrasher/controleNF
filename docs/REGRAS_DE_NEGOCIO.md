# Regras de Negócio

## 1. Nota Fiscal - fluxo de status

### Status ativos no sistema

- `recebida`
- `em_analise`
- `encaminhada`
- `devolvida`

### Status desativados (não disponíveis para seleção)

- `liquidada`
- `aguardando_pagamento`
- `paga`
- `cancelada`

## 2. Regra automática

Ao cadastrar uma nota com status `recebida`, o sistema aplica transição automática para `em_analise` após 1 minuto.

- A mudança é registrada no histórico
- Origem da mudança: `automatica`
- Responsável exibido: `Sistema`

## 3. Mudança manual de status

Pode ser feita em:

- Dashboard (tabela de notas recentes)
- Tela `Notas Fiscais`

Ao salvar novo status:

- O status anterior e novo status são gravados
- Data e hora são registradas
- Usuário responsável é registrado
- Origem da mudança: `manual`

## 4. Histórico de status

Cada nota mantém histórico de status com:

- Data/hora da mudança
- Status anterior -> status novo
- Origem (manual/automática)
- Responsável (usuário ou sistema)

A visualização é feita com expansão por `+`:

- Dashboard
- Aba Notas Fiscais

## 5. Perfis e permissões

### Superadmin (`diogo`)

- Pode incluir, editar e excluir registros
- Acesso completo

### Admin

- Pode incluir e editar
- Não pode excluir
- Pode acessar cadastros

### Usuário

- Operação básica
- Sem acesso a menus de cadastros

## 6. Regras de cadastro de Nota Fiscal

- Campo `Série`: obrigatório
- Campos de apoio reativados no formulário:
  - Despesa
  - Empenho
  - Valor empenho
  - Valor empenhado
  - Data de liquidação
  - Data de pagamento

## 7. Padrões de dados e exibição

- Data: padrão Brasil (pt-BR)
- Telefone: máscara padrão Brasil
- Valores monetários: formato `R$ 1.234,56`
- Números decimais: formato `1.234,56`

## 8. Auditoria e rastreabilidade

Além do histórico específico de status, o sistema mantém trilha de auditoria de alterações em entidades-chave.

Esse conjunto permite responder perguntas como:

- Quando a nota entrou no sistema?
- Quando passou para análise?
- Quem alterou para encaminhada ou devolvida?
