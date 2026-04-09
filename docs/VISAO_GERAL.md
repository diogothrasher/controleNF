# Visão Geral

## Objetivo do sistema

O **Controle NF (SECON)** é um sistema interno da gestão municipal para controle de:

- Notas fiscais
- Tickets de pesagem
- Movimentações e histórico
- Cadastros de apoio (fornecedor, secretaria, empenho, despesa etc.)
- Relatórios e auditoria

## Stack atual

- **Backend:** Python 3.12 + Django 5
- **Banco de dados:** PostgreSQL 16 (padrão em Docker) e SQLite (alternativo)
- **Servidor web:** Gunicorn
- **Frontend:** Django Templates + Bootstrap 5 + HTMX + JS/CSS custom
- **Static em produção local:** WhiteNoise
- **Relatórios e planilhas:** ReportLab, Pandas, OpenPyXL, xlrd, odfpy
- **Infra:** Docker Compose (`web` + `db`)

## Estrutura principal

- `app/` - código Django
- `templates/` - páginas HTML
- `static/` - CSS/JS/imagens
- `docs/` - documentação
- `scripts/` - utilitários

### Apps Django

- `accounts`: autenticação e usuários
- `cadastros`: tabelas mestre
- `documentos`: notas, tickets e fluxo de status
- `controle`: controle interno
- `auditoria`: trilha de alterações
- `relatorios`: relatórios PDF/CSV
- `core`: dashboard, permissões, utilidades

## Perfis e permissões

- **Superadmin (usuário `diogo`)**: acesso total, inclusive exclusão
- **Admin**: pode incluir/editar, sem exclusão
- **Usuário**: funções básicas, sem acesso a menus de cadastros

## Funcionalidades-chave atuais

- Dashboard modernizado com cards e histórico expansível de status da nota
- Mudança de status da nota em linha (Dashboard e tela de Notas)
- Histórico de status com data/hora, origem manual/automática e responsável
- Transição automática: `Recebida -> Em análise` após 1 minuto
- Alternância de tema claro/escuro com persistência local no navegador
- Máscaras BR para data e telefone
- Formatação monetária/númerica PT-BR nas telas
