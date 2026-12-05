# CONSTITUTION — Guia do Bairro

Este documento define as regras arquiteturais, tecnológicas e de segurança **imutáveis** do projeto **Guia do Bairro**. Qualquer agente de IA ou desenvolvedor deve respeitar estas diretrizes em todas as etapas de implementação.

## 1. Stack Tecnológica Obrigatória
- **Backend:** Python 3.12+, Flask, SQLAlchemy (ORM), Flask-Migrate (Alembic), Flask-JWT-Extended, Flask-SocketIO em modo `threading` com `simple-websocket`, Flask-CORS, Gunicorn (`gthread`, 50 threads).
- **Frontend:** React (Vite), Tailwind CSS (abordagem **Mobile-First**), React Router, Axios, `socket.io-client`, `react-easy-crop`.
- **Banco de Dados:** PostgreSQL (local em desenvolvimento; Render Managed PostgreSQL em produção).
- **Armazenamento de Mídia:** Cloudinary ou AWS S3 (nunca salvar imagens no disco local em produção, pois o filesystem do Render é efêmero).
- **Hospedagem:** Render (Web Service para Backend, Static Site para Frontend, Managed PostgreSQL).

## 2. Arquitetura e Organização do Código
- **Estilo:** Monólito Modular em Camadas no Backend + SPA Desacoplada no Frontend (Monorepo: `backend/` e `frontend/`).
- **Separação Estrita de Camadas no Backend:**
  - `routes/` (Controllers/Blueprints): apenas recebem requisições HTTP, validam entrada, aplicam decorators de autenticação/RBAC e chamam `services/`. **Proibido** acessar o banco diretamente nas rotas.
  - `services/`: concentram todas as regras de negócio, orquestração e chamadas ao serviço de mídia.
  - `repositories/`: encapsulam consultas e transações SQLAlchemy.
  - `models/`: definição das entidades SQLAlchemy.
  - `sockets/`: handlers do Flask-SocketIO (devem reutilizar `services/`).
- **Application Factory:** usar `create_app()` em `backend/app/__init__.py` e expor `app = create_app()` em `backend/wsgi.py` para o Gunicorn.

## 3. Segurança e Controle de Acesso (RBAC)
- **Senhas:** sempre armazenadas com hash `bcrypt` ou `argon2`. Nunca em texto puro.
- **Autenticação:** JWT obrigatório em todas as rotas privadas e no handshake do Socket.IO.
- **Autorização (RNF01):** o back-end deve validar obrigatoriamente o papel (`role`: `USER` ou `MERCHANT`) e a propriedade do recurso (ex.: apenas o dono do estabelecimento pode criar, editar ou deletar posts no feed principal). Nunca confiar apenas na ocultação de botões no front-end.
- **Segredos:** zero credenciais, senhas ou chaves de API no código-fonte. Tudo deve vir de variáveis de ambiente (`.env` local e Dashboard no Render).

## 4. Restrições de Escopo e Qualidade
- **Sem Escopo Extra:** não implementar pagamentos, delivery, carrinho de compras, anúncios pagos ou GPS antifraude.
- **UI/UX:** Mobile-First obrigatório (testável em 390x844 e desktop), design limpo, moderno e acessível.
- **Testes:** toda regra de negócio crítica deve ter testes automatizados em `pytest` antes de avançar para a próxima fase.
- **Protocolo de Execução para a IA:** antes de implementar qualquer fase, apresente o plano, a lista de arquivos que serão criados/alterados e eventuais dúvidas. Implemente **uma fase por vez**.