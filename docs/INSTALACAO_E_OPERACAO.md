# Instalação e Operação

## 1. Requisitos

- Docker e Docker Compose
- (Opcional sem Docker) Python 3.12 e dependências de `requirements.txt`

## 2. Subir com Docker

1. Configure `.env` (baseado em `.env.example`)
2. Suba os containers:

```bash
docker compose up -d --build
```

3. Aplique migrações:

```bash
docker compose exec -T web python manage.py migrate
```

4. (Recomendado) rode checagem:

```bash
docker compose exec -T web python manage.py check
```

5. Acesse:

- `http://localhost:8000`

## 3. Comandos de rotina

### Checagem de saúde

```bash
docker compose exec -T web python manage.py check
```

### Coletar static (quando alterar CSS/JS/templates em ambiente com cache)

```bash
docker compose exec -T web python manage.py collectstatic --noinput
docker compose restart web
```

### Migrações

```bash
docker compose exec -T web python manage.py makemigrations
docker compose exec -T web python manage.py migrate
```

### Logs

```bash
docker compose logs -f web
docker compose logs -f db
```

## 4. Variáveis importantes

- `DJANGO_SECRET_KEY` (obrigatória)
- `DJANGO_DEBUG` (`true`/`false`)
- `DJANGO_ALLOWED_HOSTS`
- `DB_ENGINE` (`postgres` ou `sqlite`)
- `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_HOST`, `POSTGRES_PORT`

## 5. Backup e restore (nível aplicação)

### Exportar backup JSON

```bash
docker compose exec -T web python manage.py backup_db --output /tmp/backup.json
```

### Restaurar (exemplo com loaddata)

```bash
docker compose exec -T web python manage.py loaddata /tmp/backup.json
```

## 6. Problemas comuns

### Alterei CSS/HTML e não refletiu

- Execute `collectstatic --noinput`
- Reinicie `web`
- Faça `Ctrl+F5` no navegador

### Erro de migração

- Verifique status:

```bash
docker compose exec -T web python manage.py showmigrations
```

- Aplique pendentes:

```bash
docker compose exec -T web python manage.py migrate
```

### Erro de conexão banco

- Verifique containers:

```bash
docker compose ps
```

- Verifique variáveis no `.env`
