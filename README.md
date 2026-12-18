# NovaTech: AI-powered e-commerce platform

[![CI](https://github.com/HF159/novatech-ai-commerce/actions/workflows/ci.yml/badge.svg)](https://github.com/HF159/novatech-ai-commerce/actions/workflows/ci.yml)
![Laravel](https://img.shields.io/badge/Laravel-12-FF2D20?logo=laravel&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-Python_3.11-009688?logo=fastapi&logoColor=white)
![React](https://img.shields.io/badge/React-19-61DAFB?logo=react&logoColor=black)
![Flutter](https://img.shields.io/badge/Flutter-3-02569B?logo=flutter&logoColor=white)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

NovaTech is an online electronics store with two AI assistants built in:

- **Shoppers** get a chat assistant in the web store. It searches the live catalog, recommends products and answers questions, with replies streamed over WebSockets.
- **Store owners** get a mobile app they can *talk to*. They ask "how were sales this week?" or "which products are running low?" and hear the answer spoken back, backed by live data from the store's API. They can also tell it to act, for example to create a coupon or email a campaign.

It is a full system rather than a single app: four services, five datastores and two clients, all started with one command.

<!-- TODO: add a 60–90 second demo video or GIF here -->
<!-- ![NovaTech demo](docs/demo.gif) -->

## Architecture

```mermaid
flowchart LR
    subgraph Clients
        WEB["Web store<br/>React 19 · TypeScript · Redux"]
        MOB["Owner app<br/>Flutter (voice)"]
    end

    subgraph Backend
        API["Commerce API<br/>Laravel 12 · Sanctum"]
        AI["AI service<br/>FastAPI · OpenAI"]
    end

    PG[(PostgreSQL<br/>catalog, orders, users)]
    MG[(MongoDB<br/>conversations, memory)]
    NJ[(Neo4j<br/>product graph)]
    RD[(Redis<br/>cache)]
    OAI{{OpenAI / ElevenLabs}}

    WEB -- REST --> API
    WEB -- "REST + WebSocket chat" --> AI
    MOB -- "REST + WebSocket voice" --> AI
    MOB -- REST --> API
    AI -- "service token" --> API
    API --> PG
    AI --> MG
    AI --> NJ
    AI --> RD
    AI --> OAI
```

| App | Path | Stack | What it does |
|---|---|---|---|
| Commerce API | [`apps/api-laravel`](apps/api-laravel) | Laravel 12, PHP 8.2+, PostgreSQL, Sanctum | Catalog, cart, checkout, orders, reviews, coupons, OTP email verification, admin endpoints (84 API routes) |
| AI service | [`apps/ai-service`](apps/ai-service) | FastAPI, OpenAI function calling, MongoDB, Neo4j, Redis, ElevenLabs | Shopping chat, owner voice assistant, graph-based recommendations, business analytics (200+ REST routes, 8 WebSocket channels) |
| Web store | [`apps/web`](apps/web) | React 19, TypeScript, Vite, Redux Toolkit, Tailwind | Storefront, cart and checkout, wishlist, AI chat widget, admin dashboard |
| Owner app | [`apps/mobile`](apps/mobile) | Flutter | Voice-first business assistant: speech in, analytics out, spoken replies |

## Highlights

- **The assistant does things, not just talks.** The AI service exposes 20+ tools to the model through OpenAI function calling, all backed by the Laravel API. "Give customers who left items in their cart a 10% coupon and email it to them" becomes a chain of real calls: find those users, create coupons, send emails.
- **Voice round-trip on mobile.** Audio is sent to the AI service and transcribed with Whisper. The service answers with live store data and the reply is spoken back (ElevenLabs or OpenAI TTS).
- **Two backends, one identity.** Laravel issues Sanctum tokens and the AI service validates them, so a single login works across both. The services talk to each other with a separate service token.
- **Graph recommendations.** Users and their category interests are stored as a graph in Neo4j. Finding users with overlapping interests drives the "users with similar preferences also liked this" suggestions.
- **One-command setup.** `docker compose` starts all seven containers with health checks and runs migrations. One more command loads demo data.
- **Tested and checked in CI.** There are feature tests for auth, checkout (stock is decremented), catalog and admin authorization, plus unit tests for JWT validation and rate limiting. A GitHub Actions job runs for each app.

## Quick start

You need Docker and an OpenAI API key. ElevenLabs is optional.

```bash
git clone https://github.com/HF159/novatech-ai-commerce.git
cd novatech-ai-commerce
cp .env.example .env          # add OPENAI_API_KEY
make up                       # build and start everything
make seed                     # demo catalog, customers and 90 days of orders
```

Without `make`, run `docker compose up -d --build`, then
`docker compose exec api php artisan db:seed --class=DemoSeeder`.

| | URL |
|---|---|
| Web store | http://localhost:5173 |
| Commerce API docs (Swagger) | http://localhost:8000/api/documentation |
| AI service docs (OpenAPI) | http://localhost:3001/docs |
| Neo4j browser | http://localhost:7474 |

**Demo accounts** (created by `make seed`):

| Role | Email | Password |
|---|---|---|
| Admin / store owner | `admin@admin.com` | `password` |
| Customer | `customer@novatech.demo` | `password` |

**Mobile app:** with the stack running, start the Flutter app and point it at your machine:

```bash
cd apps/mobile
flutter run --dart-define=API_HOST=<your-machine-LAN-ip>
```

## Running the tests

```bash
make test        # all of the below
make test-api    # Laravel feature tests (SQLite in-memory)
make test-ai     # pytest
make test-web    # TypeScript type-check + production build
```

## Screenshots

<!-- TODO: add screenshots to docs/screenshots/ and uncomment -->
<!--
| Storefront | AI shopping assistant | Admin dashboard | Owner voice app |
|---|---|---|---|
| ![](docs/screenshots/storefront.png) | ![](docs/screenshots/chat.png) | ![](docs/screenshots/admin.png) | ![](docs/screenshots/mobile.png) |
-->

## My role

<!-- TODO: write 3–5 bullets in your own words: what you designed and built, and the hardest problem you solved -->

This was built as a two-person final-year project; see [CONTRIBUTORS.md](CONTRIBUTORS.md). Each app began in its own repository, and this monorepo keeps the full commit history of all four.

## Repository layout

```
apps/
  api-laravel/   Laravel commerce API
  ai-service/    FastAPI AI service
  web/           React storefront + admin
  mobile/        Flutter owner app
docker-compose.yml
Makefile
.env.example     every variable the stack needs, in one place
```

## License

[MIT](LICENSE)
