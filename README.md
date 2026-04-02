# Ecosistema-LabMaker

Plataforma única para divulgação institucional, gestão acadêmica e coordenação de projetos dos laboratórios maker do DF.

## Estrutura principal

- `Backend/`: monólito Django com os apps `core`, `accounts`, `labs`, `portal`, `academic`, `projects` e `ops_docs`.
- `Frontend/`: templates, partials, assets locais e código-fonte do front compilado com Tailwind.
- `Docs/`: fontes versionáveis e documentos `.docx` gerados.
- `scripts/`: automações de preparação, migração, cópia de segurança e restauração do banco.

## Tecnologias

- Django Templates para renderização principal.
- Tailwind CSS compilado localmente.
- HTMX para trocas parciais pontuais.
- Alpine.js para estado leve de interface.
- Lucide para ícones locais.
- PostgreSQL em produção e SQLite por padrão no desenvolvimento local.

## Execução local

1. Crie o arquivo `.env` a partir de `.env.example`.
2. Instale as dependências com `pip install -r requirements.txt`.
3. Instale as dependências de front com `npm install`.
4. Gere os assets locais com `npm run build:frontend`.
5. Rode `python scripts/bootstrap.py`.
6. Inicie o servidor com `python Backend/manage.py runserver`.

Para desenvolvimento contínuo da interface, use `npm run watch:frontend` em um terminal separado.

## Execução com Docker

Pré-requisito: Docker Desktop instalado e em execução, com o comando `docker` disponível no terminal.

1. Crie o arquivo `.env` a partir de `.env.example`.
2. Rode `docker compose up --build`.
3. Acesse `http://localhost:8000`.

## Fluxo de uso

- Área pública: `/`, `/sobre/`, `/contato/`, `/contas/entrar/` e `/contas/cadastro/`.
- Área autenticada: `/painel/`, `/labs/`, `/academico/`, `/projetos/`, `/noticias-e-editais/` e `/painel/documentacao/`.
- Admin Django: `/painel/admin/`.
- Fluxo inicial: a pessoa cria conta, aguarda aprovação e depois passa a acessar os módulos internos conforme seu papel.

## Comandos úteis

- Build do front: `npm run build:frontend`
- Watch do front: `npm run watch:frontend`
- Migrar e coletar estáticos: `python scripts/migrate.py`
- Preparação completa do ambiente: `python scripts/bootstrap.py`
- Gerar documentação DOCX: `python Docs/scripts/generate_docs.py`
- Cópia de segurança do banco: `python scripts/backup_db.py --output backups/labmaker-backup.sql`
- Restaurar banco: `python scripts/restore_db.py backups/labmaker-backup.sql`

## Gestão de acesso

- A página inicial pública funciona como vitrine mínima de divulgação.
- Laboratórios, acadêmico, projetos, publicações completas e documentação exigem autenticação.
- Novas contas entram como `pendente`.
- A coordenação aprova ou rejeita solicitações pela fila de aprovações.
- Papéis previstos: `participante`, `instrutor`, `coordenador_lab` e `admin_plataforma`.

## Banco e persistência

- Desenvolvimento local: SQLite por padrão.
- Produção/Compose: PostgreSQL.
- As variáveis críticas ficam em `.env`.
- Fora do Docker, deixe `DATABASE_URL` ausente para usar SQLite automaticamente.

## Documentação e conformidade

- O README cobre apenas operação do sistema.
- A documentação analítica detalhada fica em `Docs/`, incluindo arquitetura do front, design system, visibilidade e responsividade.
- O front usa apenas assets locais, sem CDN e sem fontes remotas.
- O gerador de DOCX lê as docstrings e notas de manutenção em português para montar os anexos explicativos.
- Identificadores técnicos exigidos pelo Django, pelo banco ou por bibliotecas externas foram mantidos quando a tradução afetaria compatibilidade.
