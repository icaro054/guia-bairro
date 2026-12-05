# Guia do Bairro

Aplicação web para divulgação de estabelecimentos locais, com feed de postagens, avaliações e check-ins com fotos, busca e chat direto em tempo real.

## Stack

- **Back-end:** Python 3.12, Flask, SQLAlchemy, Flask-Migrate/Alembic, Flask-JWT-Extended e Flask-SocketIO em modo threading com `simple-websocket`.
- **Dados:** PostgreSQL em produção; SQLite pode ser usado nos testes automatizados.
- **Mídia:** Cloudinary para imagens de postagens, avaliações e check-ins.
- **Front-end:** React, Vite, Tailwind CSS, React Router, Axios e `socket.io-client`.
- **Hospedagem:** Render PostgreSQL, Web Service e Static Site.

## Rodar localmente

### Back-end

Use Python 3.12 e tenha um PostgreSQL local disponível. Na raiz do repositório:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r backend\requirements.txt
Copy-Item backend\.env.example backend\.env
```

Edite `backend/.env` com os dados do PostgreSQL e segredos locais. Então:

```powershell
Set-Location backend
flask --app wsgi db upgrade
flask --app wsgi run --debug
```

A API ficará disponível em `http://localhost:5000`; o health check é `GET /api/health`.
As imagens precisam de uma conta Cloudinary configurada por `CLOUDINARY_URL`.

### Front-end

Em outro terminal, na raiz do repositório:

```powershell
Copy-Item frontend\.env.example frontend\.env.local
Set-Location frontend
npm ci
npm run dev
```

A aplicação Vite ficará disponível em `http://localhost:5173`. Configure `VITE_API_URL` em `frontend/.env.local` para apontar à API.

### Testes e build

Com as dependências instaladas:

```powershell
Set-Location backend
pytest
Set-Location ..\frontend
npm test
npm run build
```

Para criar ou revisar migrações, use `flask --app wsgi db migrate -m "descrição"` e aplique-as com `flask --app wsgi db upgrade`.

## Variáveis de ambiente

| Variável | Serviço | Uso |
| --- | --- | --- |
| `DATABASE_URL` | Back-end | URL PostgreSQL; o esquema `postgres://` é normalizado para psycopg. |
| `DATABASE_SSLMODE` | Back-end | Modo SSL do PostgreSQL; `require` é configurado no Render. |
| `SECRET_KEY` | Back-end | Segredo Flask; gere um valor aleatório. |
| `JWT_SECRET_KEY` | Back-end | Segredo de assinatura JWT; gere um valor aleatório e distinto. |
| `FRONTEND_URL` | Back-end | Uma ou mais origens permitidas, separadas por vírgula; não use `*`. |
| `CLOUDINARY_URL` | Back-end | Credencial Cloudinary no formato `cloudinary://API_KEY:API_SECRET@CLOUD_NAME`. |
| `VITE_API_URL` | Front-end | URL base HTTPS da API em produção, sem necessidade de barra final. |
| `PYTHON_VERSION` | Render | Versão do runtime Python; o Blueprint fixa `3.12.8`. |

Os arquivos `backend/.env.example` e `frontend/.env.example` contêm valores ilustrativos para desenvolvimento. Não publique segredos reais nesses arquivos.

## Deploy no Render

1. Crie um **PostgreSQL** no Render e mantenha-o na mesma região do Web Service.
2. Crie/importe o Blueprint usando `render.yaml`. Ele configura o Web Service do back-end e o Static Site do front-end.
3. No Web Service, configure `FRONTEND_URL` com a origem pública do Static Site (por exemplo, `https://guia-bairro-web.onrender.com`). Para permitir uma origem de preview, separe as origens com vírgula.
4. Configure `CLOUDINARY_URL` com a credencial da conta Cloudinary. O filesystem do Render não é usado para persistir imagens.
5. No Static Site, configure `VITE_API_URL` com a URL HTTPS pública do Web Service (por exemplo, `https://guia-bairro-api.onrender.com`).
6. Faça o deploy e confirme `GET /api/health`, a persistência após reinício, upload de imagem e conexão Socket.IO sobre HTTPS/WSS.

O Blueprint configura a conexão PostgreSQL com `sslmode=require`, usa o worker `gthread` com 50 threads para WebSockets e executa as migrações antes de iniciar o Gunicorn. A partir do diretório `backend`, o comando de inicialização é:

```sh
flask --app wsgi db upgrade && gunicorn --worker-class gthread --workers 1 --threads 50 --bind 0.0.0.0:$PORT wsgi:app
```

O health check é `/api/health` e as rotas do SPA são reescritas para `/index.html`.
