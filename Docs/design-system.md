# Design System

## Direcao visual

O sistema passa a trabalhar com predominancia de preto, branco e cinza, usando o amarelo como acento principal de navegacao, destaque e CTA.

- Fundo base: preto profundo e superficies escuras.
- Contraste: branco e cinza claro para leitura e hierarquia.
- Acento: amarelo mais presente em botoes, bordas, metricas e paineis de destaque.
- Prioridade visual: a home e o Espaco Aberto devem comunicar divulgacao antes de operacao interna.

## Tokens principais

Os tokens continuam centralizados em `Frontend/src/styles/tokens.css`.

- Fundo principal: `ink-975`, `ink-950` e `ink-925`.
- Superficies: `surface-900`, `surface-850` e `surface-800`.
- Marca: `brand-300`, `brand-400` e `brand-500`.
- Texto: branco, zinco claro e cinza medio para secundaria.

## Componentes-base

- `surface-panel`: painel principal escuro, agora com contraste mais forte.
- `spotlight-panel`: painel de destaque para hero, home e vitrines publicas.
- `stat-card`: card de metrica para home e Espaco Aberto.
- `showcase-card`: card de divulgacao para labs e conteudos.
- `btn-primary`: CTA amarelo dominante.
- `btn-secondary`: acao neutra em branco/cinza.
- `pill`: metadados e estados curtos.

## Estrategia visual por camada

### Home publica

- Foco em divulgacao institucional.
- Mostrar contagem de labs, conteudos, formacoes e projetos.
- Priorizar links para `Espaco Aberto`, `laboratorios` e `conteudos`.

### Espaco Aberto

- Manter leitura editorial, vitrine e descoberta.
- Mostrar labs e conteudos produzidos sem depender de login.
- Evitar linguagem de painel ou operacao interna.

### Area autenticada

- Manter linguagem mais funcional.
- Concentrar formacao, projetos, aprovacoes e gestao.
- Exibir gestao do Espaco Aberto apenas para `admin` e `professor`.

## Tipografia e icones

- Fonte base continua local, derivada de `Segoe UI Variable`.
- Titulo continua com pilha iniciada em `Bahnschrift`.
- Icônes seguem locais via Lucide.

## Regra de manutencao

- Mudancas visuais globais devem continuar passando por `tokens.css`, `base.css` e `components.css`.
- Novas telas publicas devem reforcar o contraste preto/amarelo sem descaracterizar leitura.
- Sempre que um componente novo for introduzido na home ou no Espaco Aberto, ele deve ser documentado em `Docs`.
