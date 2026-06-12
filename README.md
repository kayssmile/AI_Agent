# AI Agent

Boilerplate for building a custom agent with FastAPI backend and Vue widget,
streaming responses, conversation history, and Laminar-based evals/tracing.

The goal is to keep the production agent simple while making it easy to test,
trace, and calibrate agent behavior during development.

## Stack

- Backend: FastAPI
- Agent runtime: OpenAI Responses API
- Frontend: Vue + Vite widget
- Streaming: Server-Sent Events
- Config: Pydantic Settings + `.env`
- Evals/tracing: Laminar, self-hosted with Docker Compose

## Setup

Copy the example environment file:

```bash
cp .env.example .env
```

Fill in:

```env
OPENAI_API_KEY=
API_KEY=change-me

LMNR_PROJECT_API_KEY=
LMNR_BASE_URL=http://host.docker.internal
LMNR_HTTP_PORT=8000
LMNR_GRPC_PORT=8001
```

`OPENAI_API_KEY` is used by the OpenAI SDK.

`API_KEY` protects this backend's chat endpoints through the `X-API-Key` header.

`LMNR_*` values are only needed when running Laminar evals/tracing.

## Run The App

Start the development stack:

```bash
docker compose -f docker-compose.dev.yml up --build
```

Services:

```text
API:    http://localhost:8010
Widget: http://localhost:5173
```

## Laminar

This project uses Laminar for evals and tracing during development. Laminar is
intended to run as a separate self-hosted Docker Compose stack.

Start Laminar separately:

```bash
git clone https://github.com/lmnr-ai/lmnr
cd lmnr
docker compose up -d
```

Laminar default services:

```text
Frontend: http://localhost:5667
HTTP API: http://localhost:8000
gRPC:     localhost:8001
```

This app uses host port `8010` for its API so Laminar can keep `8000`.

When this app runs inside Docker, use:

```env
LMNR_BASE_URL=http://host.docker.internal
```

## Evals

The first eval is a single-turn response eval:

Run it inside the API container:

```bash
docker compose -f docker-compose.dev.yml exec api python -m app.evals.run_single_turn_response
```
