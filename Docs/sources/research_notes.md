# Pesquisa e Referências de Arquitetura

## Decisões de base

- Monólito Django com renderização server-side para reduzir complexidade operacional.
- PostgreSQL como banco padrão de produção com fallback SQLite local.
- WhiteNoise para entrega local de estáticos sem depender de serviço adicional.
- Scripts em Python para preparação, migração, cópia de segurança e restauração visando portabilidade.

## Observações de reutilização

- `IF_LABs` inspirou o fluxo de projetos acadêmicos e o vínculo entre perfis e iniciativas.
- `BrainShare` inspirou a noção de comunidade acadêmica, notificações de fluxo e papéis mais ricos.
- `gptcode-site-ofc` serviu como referência de portal institucional e organização de conteúdo público.
- Nenhum código foi copiado diretamente por ausência de licença explícita nos repositórios analisados.
