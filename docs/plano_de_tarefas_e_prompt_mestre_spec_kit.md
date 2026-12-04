# TASKS — Plano de Implementação Faseado

Execute **uma fase por vez**. Ao concluir cada fase, rode os testes correspondentes e valide antes de iniciar a próxima.

## Fase 1 — Base, Infraestrutura e Monorepo
- [x] Criar estrutura `backend/` e `frontend/` conforme `docs/constitution.md`.
- [x] Configurar `backend/app/__init__.py` (`create_app`), `config.py`, `extensions.py`, `wsgi.py`, `requirements.txt` e `.env.example`.
- [x] Configurar PostgreSQL + SQLAlchemy + Flask-Migrate (`flask db init`).
- [x] Configurar `frontend/` com Vite + React + Tailwind CSS + Axios (`services/api.js`) + React Router.
- [x] Criar `render.yaml` na raiz para deploy no Render.

## Fase 2 — Autenticação, Perfis e RBAC (RF01, RF02, RF03, RF06)
- [x] Criar models `User` e `Establishment` + primeira migration.
- [x] Implementar `auth` e `users` em `repositories/`, `services/` e `routes/` com JWT, hash `bcrypt` e decorator `@role_required`.
- [x] Implementar telas Mobile-First no React: Login, Cadastro (com alternância Usuário Comum / Comerciante), Perfil Próprio (edição) e Perfil Público.
- [x] Escrever testes `pytest` para cadastro, login e proteção de rotas.

## Fase 3 — Feed, Recorte de Imagem, Busca e Tempo Real (RF04, RF05, RF11, RNF01)
- [x] Criar `services/media_service.py` (integração Cloudinary/S3).
- [x] Criar models `Post`, `PostLike`, `PostComment` + migration.
- [x] Implementar CRUD de posts restrito a `MERCHANT` (dono), feed paginado, toggle de curtidas, comentários e busca de estabelecimentos (`GET /api/establishments?q=&category=`).
- [x] Configurar eventos Socket.IO `post:like_updated` e `post:comment_created`.
- [x] Criar telas React: Feed interativo, Busca com filtros e Tela de Criar/Editar Post com `react-easy-crop`.
- [x] Escrever testes `pytest` validando RNF01 (`403` para `USER`) e unicidade de curtidas.

## Fase 4 — Check-in e Avaliações com Foto (RF07, RF08, RF09)
- [x] Criar model `CheckinReview` + migration.
- [x] Implementar `POST /api/establishments/{id}/reviews`, `POST /api/establishments/{id}/checkins`, listagem paginada e exclusão pelo autor, exigindo foto e recalculando `avg_rating` e `reviews_count`.
- [x] Criar telas de Avaliação/Check-in com upload/câmera mobile, prévia e componente de estrelas.
- [x] Estruturar Tela de Perfil do Estabelecimento com abas: Informações Gerais, Feed Oficial e Galeria de Check-ins/Avaliações.
- [x] Escrever testes `pytest` para foto obrigatória (`400`), RBAC, exclusão e recálculo de média.

## Fase 5 — Chat Direto em Tempo Real (RF10)
- [x] Criar models `Conversation` e `Message` + migration, incluindo unicidade do par cliente-estabelecimento e cascatas.
- [x] Implementar rotas REST de conversas, histórico paginado, envio e leitura; handlers Socket.IO (`chat:join`, `chat:leave`, `chat:send_message`) com validação de participante.
- [x] Criar interface Mobile-First de lista de conversas e tela de chat ao vivo, com histórico persistido e paginação sob demanda.
- [x] Escrever testes `pytest` para persistência, leitura, validação, isolamento REST/Socket.IO e teste Vitest da interface de mensagens.

## Fase 6 — Validação Final e Deploy no Render
- [x] Aplicar hardening de produção: SSL PostgreSQL, CORS multi-origem explícito, limite de upload e erros JSON.
- [x] Rodar toda a suíte `pytest` (53 aprovados), a suíte Vitest (6 aprovados), o build de produção e a cadeia de migrações em PostgreSQL limpo até `0a97ebf24cbe (head)`.
- [x] Documentar variáveis, execução local e passos de deploy no Render; revisar responsividade do feed, perfil da loja, avaliação e chat.
- [ ] Executar deploy e validar checklist pós-deploy (HTTPS, persistência no PostgreSQL, upload de mídia e WebSockets `wss://`) — requer acesso ao ambiente Render.

**Status:** validação local concluída; deploy e testes pós-deploy pendentes de acesso ao ambiente Render.

---

## Prompt Mestre para Copiar e Colar na Outra IA

> Leia obrigatoriamente os arquivos `docs/constitution.md`, `docs/spec.md` e `docs/tasks.md` antes de escrever qualquer código.
> Vamos trabalhar no paradigma Spec-Driven Development, implementando uma fase por vez.
> Comece pela **Fase 1** de `docs/tasks.md`.
> **Antes de gerar código**, apresente:
> 1. O plano técnico da Fase 1;
> 2. A lista exata de arquivos que serão criados ou modificados;
> 3. Qualquer dúvida ou ambiguidade encontrada.
> Aguarde minha aprovação antes de implementar.