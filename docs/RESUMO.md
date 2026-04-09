# Resumo de Requisitos e Decisões

- Stack: Django 5 + Templates + Bootstrap 5 + HTMX.
- Banco: PostgreSQL (preferencial) com modo SQLite via `DB_ENGINE=sqlite`.
- Entidades conforme DOCX + SQL/MD/JSON: Secretaria, Servidor, Fornecedor, Despesa, Empenho, Nota Fiscal, Ticket, Movimentação, Controle Interno, Versão.
- Regras:
  - NF: duplicidade por fornecedor + número + série + tipo + data emissão.
  - Ticket: duplicidade por placa + data + horário.
  - Empenho: número único por secretaria.
- Auditoria: tabela `HistoricoAlteracao` com rastreio por campo.
- Relatórios: Notas, Tickets, Movimentações com filtros e exportação CSV/PDF.
- Importação/Backup: `manage.py import_csv` e `manage.py backup_db`.
