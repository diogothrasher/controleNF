# Session Summary

## Projeto
SECON (Controle Interno – Notas Fiscais / Tickets)

## Stack
- Django 5
- PostgreSQL 16
- Bootstrap 5
- HTMX
- Docker + Docker Compose

## Acesso
- Local: http://localhost:8000
- LAN: http://192.168.13.73:8000 (rede local)

## Alterações desta sessão

### Infra / Docker
- Instalado Docker Compose v2 em `~/.docker/cli-plugins`.
- Stack subido com `docker compose up -d`.
- Migrations geradas e aplicadas.

### Logs
- Pasta `logs/` criada com `app.log` e `error.log`.
- Configuração de `LOGGING` atualizada em `app/secon/settings.py`.

### Usuários e permissões
- Superuser criado: `diogo` / senha `141516`.
- `diogo` promovido para `ADMIN` e superuser.
- Separado form de criação e edição de usuário:
  - `UserCreateForm` e `UserUpdateForm`.
  - Senha só valida em edição se preenchida.
- Adicionado delete de usuários (impede auto-exclusão).

### UI / Layout
- Padronização de todos os formulários com grid Bootstrap:
  - Mixin `BootstrapFormMixin` em `app/core/forms.py`.
  - Partial `templates/partials/form_fields.html`.
- “Sair” movido para o menu logo abaixo de “Usuários”.
- Rodapé fixado no fim da página (login e app):
  - “Desenvolvido por Diogo Ferreira - Técnico em informática - Matricula 301926 - SETINF (35)3690 1804”.
- Tela de backup ajustada para evitar texto estourado nos cards.
- Tela de login com logo TI (`static/logoti.png`).

### Logout
- Corrigido erro 405.
- Logout redireciona sempre para `/accounts/login/`.

## Arquivos principais alterados
- `app/secon/settings.py`
- `app/accounts/forms.py`
- `app/accounts/views.py`
- `app/accounts/urls.py`
- `app/core/forms.py`
- `templates/accounts/usuarios_form.html`
- `templates/accounts/usuarios_list.html`
- `templates/partials/form_fields.html`
- `templates/base.html`
- `templates/auth/login.html`
- `templates/backup/backup_page.html`
- `static/styles.css`
- `static/logoti.png`

## Pendências / Observações
- Se o logout ainda redirecionar para `/admin/`, verificar cache/navegador ou remover a rota `/admin/` em `app/secon/urls.py`.

---

## Registro contínuo
A partir de agora, todas as mudanças feitas deverão ser adicionadas a este arquivo.

## 2026-02-11
- Criado `AGENTS.md` com memória do projeto e regras de atualização.
