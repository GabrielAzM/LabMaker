# Ecosistema-LabMaker

Plataforma unica para divulgacao institucional, gestao academica e coordenacao de projetos dos laboratorios maker do DF.

## Estrutura principal

- `Backend/`: monolito Django com os apps `core`, `accounts`, `labs`, `portal`, `academic`, `projects` e `ops_docs`.
- `Frontend/`: templates, partials, assets locais e codigo-fonte do front compilado com Tailwind.
- `Docs/`: documentacao versionavel em MD e saidas `.docx`.
- `scripts/`: automacoes de bootstrap, migracao, backup e restauracao.

## Tecnologias

- Django Templates
- Tailwind CSS local
- HTMX
- Alpine.js
- Lucide
- PostgreSQL em producao e SQLite no desenvolvimento local

## Execucao local

1. Crie `.env` a partir de `.env.example`.
2. Instale dependencias Python com `pip install -r requirements.txt`.
3. Instale dependencias de front com `npm install`.
4. Gere assets com `npm run build:frontend`.
5. Rode `python scripts/bootstrap.py`.
6. Inicie o servidor com `python Backend/manage.py runserver`.

Para desenvolvimento continuo do front, use `npm run watch:frontend`.

## Fluxo de uso

- Area publica: `/`, `/espaco-aberto/`, `/labs/`, `/espaco-aberto/conteudos/`, `/sobre/`, `/contato/`, `/contas/entrar/` e `/contas/cadastro/`.
- Area autenticada: `/painel/`, `/academico/`, `/projetos/`, `/contas/perfil/`, `/contas/aprovacoes/`, `/labs/gestao/`, `/espaco-aberto/conteudos/gestao/` e `/painel/documentacao/`.
- Admin Django: `/painel/admin/`.
- Fluxo inicial: a pessoa solicita acesso como `professor` ou `aluno`, aguarda aprovacao e depois acessa os modulos internos conforme seu papel.

## Gestao de acesso

- A home publica prioriza divulgacao.
- O `Espaco Aberto` concentra laboratorios e conteudos produzidos em camada publica.
- Academico, projetos, aprovacoes, documentacao e CRUDs de divulgacao exigem autenticacao.
- Novas contas entram como `pendente`.
- A coordenacao aprova ou rejeita solicitacoes pela fila de aprovacoes.
- Papeis previstos: `admin`, `professor` e `aluno`.

## Comandos uteis

- Build do front: `npm run build:frontend`
- Watch do front: `npm run watch:frontend`
- Migrar e coletar estaticos: `python scripts/migrate.py`
- Preparacao completa do ambiente: `python scripts/bootstrap.py`
- Gerar documentacao DOCX: `python Docs/scripts/generate_docs.py`
- Backup do banco: `python scripts/backup_db.py --output backups/labmaker-backup.sql`
- Restaurar banco: `python scripts/restore_db.py backups/labmaker-backup.sql`

## Documentacao

- A documentacao analitica detalhada fica em `Docs/`.
- Mudancas de interface, visibilidade e CRUDs do Espaco Aberto estao registradas em arquivos `.md` dentro de `Docs/`.
