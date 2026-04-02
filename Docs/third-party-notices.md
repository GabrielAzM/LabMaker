# Third-Party Notices

## Política adotada

As bibliotecas de front são instaladas localmente por `npm`, copiadas para dentro do projeto e servidas pelo próprio Django. Não há dependência de CDN em tempo de execução.

## Bibliotecas utilizadas no front

- `tailwindcss` `4.2.2`
  Licença: `MIT`
  Uso: composição de layout, tipografia, espaçamento e responsividade.

- `@tailwindcss/cli` `4.2.2`
  Licença: `MIT`
  Uso: compilação do CSS a partir de `Frontend/src/styles/app.css`.

- `htmx.org` `2.0.8`
  Licença: `0BSD`
  Uso: trocas parciais de HTML no painel interno.

- `alpinejs` `3.15.10`
  Licença: `MIT`
  Uso: estado local leve para menu público, drawer privado e abas visuais do painel.

- `lucide` `1.7.0`
  Licença: `ISC`
  Uso: biblioteca de ícones local para navegação e ações.

## Estratégia de distribuição local

- Os arquivos minificados necessários são copiados para `Frontend/static/vendor/`.
- O script responsável por essa sincronização é `scripts/sync_frontend_vendor.mjs`.
- O build do CSS gera `Frontend/static/build/main.css`.

## Bibliotecas avaliadas e não adotadas

- `daisyUI`: não utilizada para evitar aparência de catálogo pronto.
- `Swiper`: não utilizado porque o front atual não exige carrosséis.
