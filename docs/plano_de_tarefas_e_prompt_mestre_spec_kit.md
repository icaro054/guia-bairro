# TASKS — Plano de Implementação Faseado

Execute **uma fase por vez**. Ao concluir cada fase, rode os testes correspondentes e valide antes de iniciar a próxima.

## Fase 1 — Base, Infraestrutura e Monorepo
- [ ] Criar estrutura `backend/` e `frontend/` conforme `docs/constitution.md`.
- [ ] Configurar `backend/app/__init__.py` (`create_app`), `config.py`, `extensions.py`, `wsgi.py`, `requirements.txt` e `.env.example`.
- [ ] Configurar PostgreSQL + SQLAlchemy + Flask-Migrate (`flask db init`).
- [ ] Configurar `frontend/` com Vite + React + Tailwind CSS + Axios (`services/api.js`) + React Router.
- [ ] Criar `render.yaml` na raiz para deploy no Render.

## Fase 2 — Autenticação, Perfis e RBAC (RF01, RF02, RF03, RF06)
- [ ] Criar models `User` e `Establishment` + primeira migration.
- [ ] Implementar `auth` e `users` em `repositories/`, `services/` e `routes/` com JWT, hash `bcrypt` e decorator `@role_required`.
- [ ] Implementar telas Mobile-First no React: Login, Cadastro (com alternância Usuário Comum / Comerciante), Perfil Próprio (edição) e Perfil Público.
- [ ] Escrever testes `pytest` para cadastro, login e proteção de rotas.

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
- [ ] Criar models `Conversation` e `Message` + migration.
- [ ] Implementar rotas REST de conversas/histórico e handlers Socket.IO (`chat:join`, `chat:send_message`) com validação de participante.
- [ ] Criar interface Mobile-First de lista de conversas e tela de chat ao vivo.
- [ ] Escrever testes `pytest` validando isolamento de conversas (`403`).

## Fase 6 — Validação Final e Deploy no Render
- [ ] Rodar toda a suíte `pytest` no backend e build de produção (`npm run build`) no frontend.
- [ ] Validar variáveis de ambiente no Render (`DATABASE_URL`, `SECRET_KEY`, `JWT_SECRET_KEY`, `CLOUDINARY_URL`, `FRONTEND_URL`, `VITE_API_URL`).
- [ ] Executar deploy e validar checklist pós-deploy (HTTPS, persistência no PostgreSQL, upload de mídia e WebSockets `wss://`).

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