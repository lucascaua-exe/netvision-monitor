# NETVISION Monitor

Dashboard SaaS de monitoramento de redes em tempo real. Coleta metricas de roteadores MikroTik via RouterOS API, armazena historico em banco de dados e exibe graficos interativos com autenticacao multi-usuario e geracao de relatorios PDF.

**Repositorio:** [github.com/lucascaua-exe/netvision-monitor](https://github.com/lucascaua-exe/netvision-monitor)

---

## Indice

- [Visao geral](#visao-geral)
- [Funcionalidades](#funcionalidades)
- [Stack tecnologica](#stack-tecnologica)
- [Arquitetura](#arquitetura)
- [Pre-requisitos](#pre-requisitos)
- [Instalacao e execucao](#instalacao-e-execucao)
  - [Opcao 1: Desenvolvimento local (recomendado para testes)](#opcao-1-desenvolvimento-local-recomendado-para-testes)
  - [Opcao 2: Docker Compose (producao e homologacao)](#opcao-2-docker-compose-producao-e-homologacao)
- [Primeiro acesso](#primeiro-acesso)
- [Configuracao de roteadores MikroTik](#configuracao-de-roteadores-mikrotik)
- [Comandos uteis](#comandos-uteis)
- [API REST](#api-rest)
- [Variaveis de ambiente](#variaveis-de-ambiente)
- [Estrutura do projeto](#estrutura-do-projeto)
- [Deploy](#deploy)
- [Licenca](#licenca)

---

## Visao geral

O **NETVISION** e um painel web completo voltado a operadores de rede, ISPs e equipes de infraestrutura. O sistema conecta-se a roteadores MikroTik pela API RouterOS, coleta metricas em intervalos configuraveis e apresenta dashboards responsivos acessiveis via navegador.

Fluxo principal:

1. Cadastro de roteadores MikroTik com credenciais de API
2. Coleta periodica de metricas (Celery Beat + Worker)
3. Persistencia no PostgreSQL (ou SQLite em desenvolvimento)
4. Exibicao em tempo real no front-end via Chart.js
5. Geracao de relatorios PDF sob demanda

---

## Funcionalidades

| Modulo | Descricao |
|--------|-----------|
| Dashboard | Resumo de roteadores online/offline, latencia media, CPU e banda total |
| Roteadores | CRUD de dispositivos MikroTik, teste de conexao e coleta manual |
| Metricas | Historico de CPU, latencia, RX/TX e status de interfaces |
| Relatorios | PDF diario, semanal, mensal ou personalizado |
| Autenticacao | Login com perfis Admin, Operador e Visualizador |
| Admin Django | Painel administrativo completo em `/admin/` |

---

## Stack tecnologica

| Camada | Tecnologia |
|--------|------------|
| Back-end | Python 3.11, Django 4.x, Django REST Framework |
| Banco de dados | PostgreSQL (producao) / SQLite (desenvolvimento local) |
| Cache e filas | Redis, Celery, Celery Beat |
| Front-end | HTML5, Bootstrap 5, Chart.js, JavaScript |
| Integracao | MikroTik RouterOS API (`librouteros`) |
| Relatorios | ReportLab (PDF) |
| Infraestrutura | Docker, Docker Compose, Gunicorn, WhiteNoise |

---

## Arquitetura

```
┌─────────────┐     RouterOS API      ┌──────────────┐
│  MikroTik   │ ◄──────────────────── │ Celery Worker│
│  Roteadores │                       └──────┬───────┘
└─────────────┘                              │
                                             ▼
┌─────────────┐     REST API          ┌──────────────┐     ┌─────────────┐
│  Browser    │ ◄──────────────────── │ Django (DRF) │ ◄── │ PostgreSQL  │
│  Chart.js   │                       └──────┬───────┘     └─────────────┘
└─────────────┘                              │
                                             ▼
                                      ┌──────────────┐
                                      │    Redis     │
                                      │ cache + fila │
                                      └──────────────┘
```

**Servicos Docker Compose:**

| Servico | Funcao |
|---------|--------|
| `web` | Aplicacao Django (Gunicorn) |
| `db` | PostgreSQL 16 |
| `redis` | Cache e broker Celery |
| `celery` | Worker de coleta de metricas |
| `celery-beat` | Agendador de tarefas periodicas |

---

## Pre-requisitos

**Desenvolvimento local:**

- Python 3.10 ou superior
- pip e venv

**Docker (producao/homologacao):**

- Docker 24+
- Docker Compose v2

**Rede (para coleta real):**

- Roteador MikroTik com API RouterOS habilitada
- Conectividade de rede entre o servidor e o roteador

---

## Instalacao e execucao

### Opcao 1: Desenvolvimento local (recomendado para testes)

Ideal para desenvolvimento no Windows ou Linux sem instalar PostgreSQL/Redis. Utiliza SQLite e cache em memoria.

**Passo 1 — Clone o repositorio**

```bash
git clone https://github.com/lucascaua-exe/netvision-monitor.git
cd netvision-monitor
```

**Passo 2 — Configure o ambiente**

```bash
cp .env.example .env
```

O arquivo `.env` ja vem com `USE_SQLITE=true` para funcionar imediatamente.

**Passo 3 — Instale dependencias e aplique migracoes**

Windows (PowerShell):

```powershell
.\scripts\setup.ps1
```

Linux/macOS:

```bash
chmod +x scripts/setup.sh
./scripts/setup.sh
```

Ou manualmente:

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Linux/macOS
source venv/bin/activate

pip install -r requirements.txt
python manage.py migrate
python manage.py collectstatic --noinput
```

**Passo 4 — Crie um usuario administrador**

```bash
python manage.py createsuperuser
```

**Passo 5 — Inicie o servidor**

```bash
python manage.py runserver
```

Acesse: **http://127.0.0.1:8000**

> **Nota:** No modo SQLite, a coleta automatica via Celery nao esta ativa. Use `python manage.py collect_metrics` ou o botao **Coletar agora** no painel.

---

### Opcao 2: Docker Compose (producao e homologacao)

Ambiente completo com PostgreSQL, Redis, Celery Worker e Celery Beat.

**Passo 1 — Configure o ambiente Docker**

```bash
cp .env.docker.example .env
```

**Passo 2 — Suba os containers**

```bash
docker compose up --build -d
```

Ou use o script auxiliar:

```bash
chmod +x scripts/docker-up.sh
./scripts/docker-up.sh
```

**Passo 3 — Verifique os servicos**

```bash
docker compose ps
docker compose logs -f web
```

Acesse: **http://localhost:8000**

Na primeira execucao, se `CREATE_SUPERUSER=true` estiver no `.env`, o usuario padrao e criado automaticamente (veja [Primeiro acesso](#primeiro-acesso)).

**Parar os servicos:**

```bash
docker compose down
```

**Parar e remover volumes (reset completo do banco):**

```bash
docker compose down -v
```

---

## Primeiro acesso

| Ambiente | URL | Credenciais |
|----------|-----|-------------|
| Dashboard | http://localhost:8000 | Usuario criado no `createsuperuser` |
| Admin Django | http://localhost:8000/admin | Mesmo usuario (precisa `is_staff=True`) |
| Docker (auto) | http://localhost:8000 | `admin` / `admin123` (se `CREATE_SUPERUSER=true`) |

Perfis de usuario disponiveis:

| Perfil | Permissoes |
|--------|------------|
| Administrador | Acesso total, todos os roteadores |
| Operador | Gerencia roteadores e coleta |
| Visualizador | Apenas leitura de dashboards |

---

## Configuracao de roteadores MikroTik

No roteador, habilite a API e crie um usuario de leitura:

```routeros
/ip service enable api
/ip service set api port=8728
/user group add name=monitor policy=read,api,!local,!telnet,!ssh,!ftp,!reboot
/user add name=monitor group=monitor password=senha_segura
```

No NETVISION:

1. Acesse **Roteadores** no menu
2. Clique em **Adicionar Roteador**
3. Preencha IP, porta (8728), usuario e senha
4. Use **Testar conexao** antes de salvar
5. As metricas serao coletadas automaticamente a cada 60 segundos (modo Docker)

---

## Comandos uteis

```bash
# Coleta manual de metricas (todos os roteadores ativos)
python manage.py collect_metrics

# Coleta de um roteador especifico
python manage.py collect_metrics --router-id 1

# Enfileirar coleta via Celery (requer Redis)
python manage.py collect_metrics --async

# Verificar integridade do projeto
python manage.py check

# Shell interativo Django
python manage.py shell
```

**Docker:**

```bash
# Executar comando dentro do container web
docker compose exec web python manage.py collect_metrics

# Criar superusuario manualmente
docker compose exec web python manage.py createsuperuser

# Ver logs do worker Celery
docker compose logs -f celery celery-beat
```

---

## API REST

Todas as rotas exigem autenticacao por sessao (login no dashboard).

| Metodo | Endpoint | Descricao |
|--------|----------|-----------|
| GET | `/api/dashboard/summary/` | Resumo geral do dashboard |
| GET | `/api/routers/` | Listar roteadores |
| POST | `/api/routers/` | Cadastrar roteador |
| GET | `/api/routers/{id}/` | Detalhes do roteador |
| POST | `/api/routers/{id}/test_connection/` | Testar conexao RouterOS |
| POST | `/api/routers/{id}/collect_now/` | Disparar coleta imediata |
| GET | `/api/routers/{id}/metrics/` | Metricas historicas |
| GET | `/api/routers/{id}/charts/?hours=6` | Dados para graficos Chart.js |
| GET | `/api/routers/{id}/interfaces/` | Status das interfaces |
| GET | `/api/reports/` | Listar relatorios |
| POST | `/api/reports/` | Gerar novo relatorio PDF |

---

## Variaveis de ambiente

| Variavel | Padrao (local) | Descricao |
|----------|----------------|-----------|
| `DEBUG` | `True` | Modo debug Django |
| `SECRET_KEY` | — | Chave secreta (obrigatoria em producao) |
| `ALLOWED_HOSTS` | `localhost,127.0.0.1` | Hosts permitidos |
| `USE_SQLITE` | `true` | Usa SQLite em vez de PostgreSQL |
| `POSTGRES_DB` | `monitoramento` | Nome do banco PostgreSQL |
| `POSTGRES_USER` | `monitor` | Usuario PostgreSQL |
| `POSTGRES_PASSWORD` | `monitor123` | Senha PostgreSQL |
| `POSTGRES_HOST` | `localhost` / `db` | Host do banco |
| `POSTGRES_PORT` | `5432` | Porta PostgreSQL |
| `REDIS_URL` | `redis://localhost:6379/0` | URL do Redis (cache) |
| `CELERY_BROKER_URL` | `redis://localhost:6379/1` | URL do broker Celery |
| `METRICS_INTERVAL` | `60` | Intervalo de coleta em segundos |
| `CREATE_SUPERUSER` | — | Cria admin automatico no Docker |

Arquivos de referencia:

- `.env.example` — desenvolvimento local
- `.env.docker.example` — Docker Compose

---

## Estrutura do projeto

```
netvision-monitor/
├── accounts/              # Usuarios, autenticacao e perfis de acesso
├── config/                # Settings Django, URLs, Celery e WSGI
├── dashboard/             # Views do painel web
├── metrics/               # Modelos de metricas, API e tasks Celery
│   └── management/
│       └── commands/
│           └── collect_metrics.py
├── reports/               # Relatorios PDF (ReportLab)
├── routers/               # Roteadores MikroTik, interfaces e servico API
├── scripts/               # Scripts de setup (setup.ps1, setup.sh, docker-up.sh)
├── static/                # CSS, JavaScript e imagens
│   ├── css/style.css
│   ├── js/
│   └── img/
├── templates/             # Templates HTML (Bootstrap 5)
├── logo/                  # Logo oficial (fonte)
├── .github/workflows/     # CI com GitHub Actions
├── docker-compose.yml     # Orquestracao de servicos
├── Dockerfile             # Imagem da aplicacao
├── entrypoint.sh          # Inicializacao do container web
├── manage.py
├── requirements.txt
├── .env.example
├── .env.docker.example
└── README.md
```

---

## Deploy

### Railway / VPS com Docker

1. Faca fork ou push deste repositorio
2. Configure as variaveis de ambiente com base em `.env.docker.example`
3. Defina `DEBUG=False` e uma `SECRET_KEY` forte
4. Ajuste `ALLOWED_HOSTS` com o dominio de producao
5. Suba com `docker compose up -d`
6. Configure um proxy reverso (Nginx/Caddy) com HTTPS na frente da porta 8000

### Checklist de producao

- [ ] `DEBUG=False`
- [ ] `SECRET_KEY` unica e segura
- [ ] `USE_SQLITE=false` com PostgreSQL gerenciado
- [ ] Redis disponivel para cache e Celery
- [ ] `CREATE_SUPERUSER=false` apos primeiro deploy
- [ ] Backup periodico do banco PostgreSQL
- [ ] HTTPS configurado no proxy reverso

---

## Publicar no GitHub

Se voce for clonar ou contribuir com este projeto, use o repositorio oficial:

```text
https://github.com/lucascaua-exe/netvision-monitor
```

Para enviar alteracoes locais (primeira vez):

```bash
git remote add origin https://github.com/lucascaua-exe/netvision-monitor.git
git branch -M main
git push -u origin main
```

Se o remote ja existir, atualize a URL:

```bash
git remote set-url origin https://github.com/lucascaua-exe/netvision-monitor.git
git push -u origin main
```

---

## Licenca

Este projeto esta licenciado sob a [MIT License](LICENSE).

---

**NETVISION** — Network Monitoring Dashboard  
Powered by MikroTik RouterOS API, Django, Python and Chart.js
