# Controle Interno – Notas Fiscais / Tickets (SECON)

Sistema web interno para a Prefeitura de Varginha, com Django 5, PostgreSQL, Bootstrap 5 e HTMX.

## Requisitos
- Python 3.11+ (para rodar local)
- PostgreSQL 14+ (para PROD/DEV)
- Docker + Docker Compose (opcional)

## Estrutura
- `app/`: projeto Django
- `templates/` e `static/`: interface (UI)
- `assets/`: referências visuais e modelos fornecidos
- `scripts/`: utilitários (auditoria SQL, etc.)
- `docs/`: documentação resumida

## Configuração (Docker)
1. Copie o `.env.example` para `.env` e ajuste se necessário.
2. Suba os containers:

```bash
docker compose up -d
```

3. Rode migrations:

```bash
docker compose exec web python manage.py makemigrations
docker compose exec web python manage.py migrate
```

4. Crie o superuser ou use o seed DEV:

```bash
docker compose exec web python manage.py createsuperuser
# ou
 docker compose exec web python manage.py seed_dev
```

5. Acesse:

```
http://localhost:8000
```

## Configuração (Local sem Docker)
1. Crie um ambiente virtual e instale dependências:

```bash
python3 -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
```

2. Configure `.env` (ou exporte variáveis). Para SQLite:

```
DB_ENGINE=sqlite
```

3. Rode migrations:

```bash
python manage.py makemigrations
python manage.py migrate
```

4. Crie usuário admin/seed:

```bash
python manage.py seed_dev
```

5. Rode o servidor:

```bash
python manage.py runserver
```

## Auditoria (PostgreSQL)
Por padrão, em SQLite a auditoria usa `signals`.
Para PostgreSQL, execute as triggers (recomendado pelo DOCX):

```bash
psql -h localhost -U secon -d secon -f scripts/enable_audit.sql
```

O sistema define `SET app.usuario_id` via middleware para registrar o usuário responsável.

## Importação e Backup
- Importação CSV:

```bash
python manage.py import_csv --model cadastros.Fornecedor --file caminho.csv
```

- Backup JSON:

```bash
python manage.py backup_db --output backup.json
```

## Observações
- Regras de duplicidade:
  - NF: fornecedor + número + série + tipo + data de emissão.
  - Ticket: placa + data + horário.
  - Empenho: número único por secretaria.
- Histórico é imutável (sem exclusão via UI).
- A interface suporta alternância entre modo claro e modo escuro, com persistência no navegador.

## Documentação Completa
- Índice principal: `docs/README_PROJETO.md`
- Visão geral: `docs/VISAO_GERAL.md`
- Instalação e operação: `docs/INSTALACAO_E_OPERACAO.md`
- Regras de negócio: `docs/REGRAS_DE_NEGOCIO.md`
