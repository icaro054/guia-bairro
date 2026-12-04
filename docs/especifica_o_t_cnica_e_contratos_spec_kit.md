# SPEC — Guia do Bairro

## 1. Objetivo
Centralizar a divulgação de estabelecimentos locais (restaurantes, serviços de manutenção e comércios em geral) por meio de um feed interativo, perfis dedicados, sistema de check-in com avaliações por foto e chat direto em tempo real.

## 2. Requisitos Funcionais (RF)
- **RF01:** Cadastro e autenticação de donos de estabelecimentos (`role = MERCHANT`).
- **RF02:** Cadastro e autenticação de usuários comuns (`role = USER`).
- **RF03:** Tela única de login para todos os usuários.
- **RF04:** Feed interativo cronológico reverso com postagens (imagens + legendas), curtidas e comentários em tempo real.
- **RF05:** Tela de criação e edição de postagens com ferramenta de recorte (`crop`) de imagem e legenda (exclusivo para `MERCHANT`).
- **RF06:** Visualização e edição de perfil próprio + visualização de perfis de estabelecimentos (informações gerais) e outros usuários.
- **RF07:** Tela de avaliação de estabelecimentos (1 a 5 estrelas + comentário) com **envio obrigatório de foto tirada no local**, anexada ao perfil da loja.
- **RF08:** Perfil do estabelecimento dividido em seções/abas: (1) Feed oficial do estabelecimento e (2) Galeria de fotos/avaliações de usuários que fizeram check-in.
- **RF09:** Sessão para o público em geral realizar check-in no estabelecimento e publicar no feed individual/galeria da loja.
- **RF10:** Chat direto em tempo real (1-para-1) entre usuário comum e dono do estabelecimento.
- **RF11:** Filtro de busca de estabelecimentos por nome, categoria e palavra-chave.

## 3. Requisitos Não Funcionais (RNF)
- **RNF01:** Usuários comuns (`USER`) são estritamente proibidos de criar, editar ou deletar postagens no feed principal (`403 Forbidden`).
- **RNF02:** Interface responsiva **Mobile-First**.
- **RNF03:** Visual moderno, cores agradáveis e boa usabilidade.
- **RNF04:** Paginação obrigatória nas listagens de feed, buscas e mensagens.

## 4. Modelagem de Dados (PostgreSQL / SQLAlchemy)
Todas as tabelas usam `UUID` como chave primária (`id`) e timestamps em UTC.

1. **`users`**: `id`, `name`, `email` (UNIQUE), `password_hash`, `role` (ENUM: `USER`, `MERCHANT`), `avatar_url`, `bio`, `created_at`.
2. **`establishments`**: `id`, `owner_id` (FK -> `users.id`, UNIQUE), `name`, `category`, `description`, `address`, `phone`, `opening_hours`, `cover_url`, `avg_rating` (DECIMAL(3,2), default 0), `reviews_count` (INT, default 0), `created_at`.
3. **`posts`**: `id`, `establishment_id` (FK -> `establishments.id`), `image_url`, `caption`, `likes_count` (INT, default 0), `created_at`, `updated_at`.
4. **`post_likes`**: `id`, `post_id` (FK -> `posts.id`), `user_id` (FK -> `users.id`), `created_at`. **Constraint:** `UNIQUE(post_id, user_id)`.
5. **`post_comments`**: `id`, `post_id` (FK -> `posts.id`), `user_id` (FK -> `users.id`), `content` (TEXT), `created_at`.
6. **`checkins_reviews`**: `id`, `establishment_id` (FK -> `establishments.id`, cascade delete), `user_id` (FK -> `users.id`), `entry_type` (`REVIEW` ou `CHECKIN`), `rating` (INT 1..5, obrigatório para avaliação e opcional para check-in), `comment` (TEXT obrigatório), `photo_url` (NOT NULL), `created_at`.
7. **`conversations`**: `id` (UUID string), `user_id` (FK -> `users.id`), `establishment_id` (FK -> `establishments.id`, cascade delete), `created_at`, `updated_at`. **Constraint:** `UNIQUE(user_id, establishment_id)`, garantindo uma conversa por cliente e estabelecimento.
8. **`messages`**: `id` (UUID string), `conversation_id` (FK -> `conversations.id`, cascade delete), `sender_id` (FK -> `users.id`), `content` (TEXT NOT NULL), `is_read` (BOOL, default False), `created_at`.

## 5. Contratos de API (REST + WebSockets)

### Autenticação & Perfis
- `POST /api/auth/register` — Público. Body: `{ name, email, password, role, establishment?: { name, category, address, phone } }`. Retorna `201`.
- `POST /api/auth/login` — Público. Body: `{ email, password }`. Retorna `200` com `{ access_token, user }`.
- `GET /api/users/me` | `PUT /api/users/me` — JWT. Visualiza/edita perfil próprio.
- `GET /api/users/{id}` — JWT. Visualiza perfil público de outro usuário.

### Estabelecimentos & Busca
- `GET /api/establishments?q=&category=&page=1&limit=10` — JWT. Busca filtrada e paginada.
- `GET /api/establishments/{id}` — JWT. Retorna dados gerais, `avg_rating`, `reviews_count`.
- `PUT /api/establishments/{id}` — JWT (`MERCHANT` dono). Atualiza informações da loja.

### Feed, Posts, Curtidas & Comentários
- `GET /api/posts?page=1&limit=10&establishment_id=` — JWT. Feed cronológico reverso (ou filtrado por loja).
- `GET /api/posts/{id}` — JWT. Retorna detalhes da postagem para edição.
- `GET /api/establishments/{id}/posts?page=1&limit=10` — JWT. Feed oficial paginado do estabelecimento.
- `POST /api/posts` — JWT (`MERCHANT`). `multipart/form-data` (`image`, `caption`); imagem JPG/JPEG, PNG ou WEBP de até 5 MB enviada ao Cloudinary. Retorna `201`.
- `PUT /api/posts/{id}` | `DELETE /api/posts/{id}` — JWT (`MERCHANT` dono do post). Retorna `200` ou `403`.
- `POST /api/posts/{id}/like` — JWT. Toggle curtida, atualiza `likes_count` e emite WS `post:like_updated`.
- `GET /api/posts/{id}/comments` | `POST /api/posts/{id}/comments` — JWT. Lista/cria comentário e emite WS `post:comment_created`.
- Handshake Socket.IO autenticado por JWT; eventos de feed são enviados aos clientes conectados e autenticados.

### Check-in & Avaliações
- `POST /api/establishments/{id}/reviews` — JWT (`USER`). `multipart/form-data` (`rating` obrigatório de 1 a 5, `comment` não vazio, `photo` obrigatória). Cria uma avaliação e recalcula a média e a contagem.
- `POST /api/establishments/{id}/checkins` — JWT. `multipart/form-data` (`photo` e `comment` obrigatórios, `rating` opcional somente para `USER`). O proprietário não pode fazer check-in na própria loja.
- `GET /api/establishments/{id}/checkins-reviews?type=all|review|checkin&page=1&limit=12` — JWT. Lista a galeria em ordem cronológica reversa, com autor e resumo de avaliações.
- `DELETE /api/checkins-reviews/{id}` — JWT. Somente o autor pode excluir; a média e a contagem são recalculadas na mesma transação quando havia nota.
- Fotos aceitas: JPG/JPEG, PNG ou WEBP, até 5 MB, enviadas ao Cloudinary. Entradas sem nota não alteram a média nem a contagem; avaliações e check-ins permanecem separados do feed principal.

### Chat Direto
- `GET /api/chats` — JWT. Lista conversas em que o usuário é cliente ou dono do estabelecimento, por `updated_at DESC`, com `other_party` (`name`, `avatar_url`/`cover_url`, `establishment_id`), prévia de `last_message` e `unread_count`.
- `POST /api/chats` — JWT (`USER`). Body: `{ "establishment_id": "..." }`. Cria conversa (`201`) ou retorna a existente (`200`); o dono não pode iniciar conversa com a própria loja.
- `GET /api/chats/{id}/messages?page=1&limit=30` — JWT (somente participantes). Retorna mensagens persistidas em ordem cronológica; a primeira página contém as 30 mais recentes e páginas anteriores podem ser carregadas sob demanda.
- `POST /api/chats/{id}/messages` — JWT (somente participantes). Body: `{ "content": "..." }`. Rejeita conteúdo vazio (`400`), persiste a mensagem, atualiza `conversations.updated_at`, emite `chat:new_message` para a sala e retorna `201`.
- `PATCH /api/chats/{id}/read` — JWT (somente participantes). Marca como lidas as mensagens enviadas pela outra parte.
- Usuário que não participa recebe `403` ao consultar histórico, enviar mensagem ou marcar leitura. O conteúdo é validado e persistido pelo mesmo `ChatService` usado no REST e no Socket.IO.
- **WebSockets (Flask-SocketIO):**
  - Handshake autenticado via token JWT.
  - `chat:join` (`{ conversation_id }`) — valida participação antes de entrar na sala `chat_{id}`; caso contrário, emite erro e nega a entrada.
  - `chat:leave` (`{ conversation_id }`) — sai da sala `chat_{id}`.
  - `chat:send_message` (`{ conversation_id, content }`) — valida participação e conteúdo, persiste via `ChatService` e emite `chat:new_message` à sala com `id`, `conversation_id`, `sender_id`, `sender_name`, `content`, `is_read` e `created_at`.

## 6. Critérios de Aceitação (Gherkin)

### Cenário A — Bloqueio de Postagem por Usuário Comum (RNF01)
- **Dado** um usuário autenticado com `role = USER`
- **Quando** ele envia `POST /api/posts`, `PUT /api/posts/{id}` ou `DELETE /api/posts/{id}`
- **Então** a API deve retornar `403 Forbidden` e não alterar o banco.

### Cenário B — Avaliação com Foto Obrigatória (RF07 / RF08)
- **Dado** um usuário `USER` autenticado enviando avaliação para um estabelecimento
- **Quando** a requisição não contiver o arquivo `photo`
- **Então** a API deve retornar `400 Bad Request` informando que a foto no local é obrigatória.
- **Quando** a requisição contiver `photo`, `rating` (1..5) e `comment`
- **Então** a API deve fazer upload para o storage externo, salvar em `checkins_reviews`, recalcular `avg_rating` e retornar `201 Created`.

### Cenário C — Isolamento do Chat Direto (RF10)
- **Dado** um usuário autenticado que não faz parte da conversa `X`
- **Quando** ele tenta acessar o histórico, enviar mensagem ou marcar leitura em `X`, ou emitir `chat:join`/`chat:send_message` para `X`
- **Então** a API deve negar o acesso (`403 Forbidden`).

### Cenário D — Mensagem Direta Persistida (RF10)
- **Dado** um usuário comum e o dono de um estabelecimento participantes de uma conversa
- **Quando** qualquer participante envia uma mensagem não vazia pelo REST ou Socket.IO
- **Então** a mensagem deve ser persistida, atualizar `updated_at` da conversa e ser recebida na sala `chat_{id}`; conteúdo vazio deve retornar `400` no REST ou erro no socket.

## 7. Status da Fase 6
- **Validação local concluída:** hardening, documentação, testes e migrações.
- Back-end: `pytest` — 53 testes aprovados.
- Front-end: Vitest — 6 testes aprovados; `npm run build` concluído sem warnings.
- Migrações: aplicadas em PostgreSQL limpo até `0a97ebf24cbe (head)`.
- **Pendente:** deploy e checklist pós-deploy no Render, que requerem acesso ao ambiente e às credenciais do projeto.