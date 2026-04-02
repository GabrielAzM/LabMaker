# Design System

## Direção visual

O sistema segue uma linha institucional, sóbria e contemporânea. O amarelo existe como acento; o protagonismo visual vem do contraste entre fundo escuro, superfícies controladas e tipografia ampla.

## Tokens principais

Os tokens ficam em `Frontend/src/styles/tokens.css`.

- Fundo principal: `ink-975` e `ink-950`.
- Superfícies: variações em `surface-900`, `surface-850` e `surface-800`.
- Destaque: `brand-300`, `brand-400` e `brand-500`.
- Texto principal: branco e zinco claro.

## Tipografia

- Fonte base: pilha local derivada de `Segoe UI Variable`.
- Fonte de destaque: pilha local iniciada por `Bahnschrift`.
- Títulos trabalham com tracking mais fechado e escala maior.
- Textos corridos usam largura controlada para preservar leitura.

## Componentes-base

- `surface-panel`: bloco principal para seções e páginas.
- `surface-card`: bloco secundário para itens menores.
- `btn-primary`: ação principal com amarelo.
- `btn-secondary`: ação neutra.
- `btn-ghost`: ação discreta.
- `pill`: metadados curtos e estados.

## Uso de ícones

- Todos os ícones vêm de Lucide carregado localmente.
- O atributo `data-lucide` é usado nos templates.
- A atualização dos ícones acontece no carregamento inicial e após swaps do HTMX.

## Interação e movimento

- Alpine.js cuida apenas de estados simples de navegação.
- HTMX entra somente em trocas parciais úteis, como as abas do painel.
- O sistema evita animação excessiva, glow artificial e ornamentos desnecessários.
