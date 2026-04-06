# Play-Test

## Objetivo

Este arquivo descreve o passo a passo para iniciar o projeto localmente e validar o funcionamento basico da aplicacao.

## Pre-requisitos

- Python 3.13 ou compativel
- Node.js com `npm`
- PowerShell ou terminal equivalente

## 1. Preparacao inicial

Na raiz do projeto:

```powershell
Copy-Item .env.example .env
```

Edite o arquivo `.env` e defina pelo menos:

- `DJANGO_SECRET_KEY`
- `LABMAKER_ADMIN_USERNAME`
- `LABMAKER_ADMIN_EMAIL`
- `LABMAKER_ADMIN_PASSWORD`

Credencial admin padrao:

- usuario: `admin`
- senha: `admin123!`
- e-mail tecnico: `admin@labmaker.local`

Instale as dependencias Python:

```powershell
python -m pip install -r requirements.txt
```

Instale as dependencias do front:

```powershell
npm install
```

## 2. Inicializacao completa do ambiente

Gere os assets do front:

```powershell
npm run build:frontend
```

Execute o bootstrap do projeto:

```powershell
python scripts/bootstrap.py
```

O script faz:

- `migrate`
- `collectstatic --noinput`
- `bootstrap_labmaker --with-demo-content`

Isso cria a base inicial, conteudo de demonstracao e o usuario admin definido no `.env`.

## 3. Subida local da aplicacao

Inicie o servidor Django:

```powershell
python Backend/manage.py runserver
```

A aplicacao fica disponivel em:

- `http://127.0.0.1:8000/`
- `http://localhost:8000/`

Se estiver desenvolvendo interface, em outro terminal rode:

```powershell
npm run watch:frontend
```

## 4. Fluxo diario de manutencao

Quando houver mudancas de modelo ou estaticos:

```powershell
python scripts/migrate.py
```

Se houver apenas mudanca visual:

```powershell
npm run build:frontend
```

## 5. Play-test manual

### Home e camada publica

1. Abrir `/`
2. Confirmar destaque visual da home
3. Abrir `Espaco Aberto`
4. Validar listagem publica de laboratorios em `/labs/`
5. Validar listagem publica de conteudos em `/espaco-aberto/conteudos/`

### Acesso e perfis

1. Abrir `/contas/cadastro/`
2. Confirmar que o formulario permite solicitar perfil `professor` ou `aluno`
3. Entrar com a conta admin padrao:
   usuario `admin`
   senha `admin123!`
4. Validar a fila de aprovacoes em `/contas/aprovacoes/`

### Area interna

1. Abrir `/painel/`
2. Confirmar acesso ao modulo `Academico`
3. Confirmar acesso ao modulo `Projetos`
4. Confirmar acesso ao `Perfil`

### CRUDs do Espaco Aberto

Com conta `admin`:

1. Abrir `/labs/gestao/`
2. Criar um laboratorio
3. Editar o laboratorio
4. Remover o laboratorio de teste
5. Abrir `/espaco-aberto/conteudos/gestao/`
6. Criar um conteudo publico
7. Editar o conteudo
8. Remover o conteudo de teste

Com conta `professor` aprovada:

1. Confirmar acesso apenas ao escopo do proprio laboratorio
2. Validar edicao de laboratorio do escopo
3. Validar criacao e edicao de conteudo do escopo

Com conta `aluno` aprovada:

1. Confirmar acesso ao painel
2. Confirmar ausencia de permissao para CRUDs de divulgacao

## 6. Testes automatizados

Executar a suite completa:

```powershell
python -m pytest
```

Executar checagem do Django:

```powershell
python Backend/manage.py check
```

Verificar se ha migracoes pendentes:

```powershell
python Backend/manage.py makemigrations --check --dry-run
```

## 7. Resultado esperado

Ao final do processo:

- a home publica deve abrir corretamente
- o `Espaco Aberto` deve listar laboratorios e conteudos
- a area autenticada deve responder por perfil
- os CRUDs de laboratorios e conteudos devem funcionar
- `python -m pytest` deve concluir sem falhas

## 8. Observacao

Se o `.env` nao sobrescrever os valores, o bootstrap usa `admin / admin123!` como credencial inicial.
