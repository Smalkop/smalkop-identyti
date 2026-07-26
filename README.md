# Smalkop Identity

Módulo de autenticación e identidad de la Plataforma Smalkop.

## Stack

- Python 3.12+ / FastAPI / SQLAlchemy 2.0 asíncrono
- PostgreSQL 16 / Alembic
- JWT (access + refresh token) / Argon2
- Rate limiting con slowapi
- Envío de emails con Resend (interfaz abstracta intercambiable)

## Requisitos

- Docker + docker-compose

## Levantar entorno local

```bash
# 1. Clonar y entrar al directorio
cd smalkop-identity

# 2. Copiar variables de entorno
cp .env.example .env
# Editar .env con valores reales (JWT_SECRET_KEY, INTERNAL_API_KEY, etc.)

# 3. Levantar servicios
docker compose up --build
```

La API queda disponible en `http://localhost:8000`.
Documentación interactiva: `http://localhost:8000/docs`.

## Variables de entorno principales

| Variable | Descripción | Default |
|---|---|---|
| `DATABASE_URL` | Conexión a PostgreSQL (async) | `postgresql+asyncpg://smalkop:smalkop@db:5432/smalkop_identity` |
| `JWT_SECRET_KEY` | Clave secreta para firmar JWT | *(requerido)* |
| `INTERNAL_API_KEY` | API Key para comunicación entre módulos Smalkop | *(requerido)* |
| `RESEND_API_KEY` | API Key de Resend para envío de emails | *(opcional, si se omite se usan logs)* |
| `EMAIL_FROM` | Remitente de emails | `noreply@smalkop.com` |
| `RATE_LIMIT_LOGIN_PER_MINUTE` | Intentos máximos de login por minuto | `5` |

## Endpoints

| Método | Ruta | Descripción |
|---|---|---|
| POST | `/auth/register` | Registro de usuario |
| POST | `/auth/login` | Inicio de sesión |
| POST | `/auth/refresh` | Renovar access token |
| POST | `/auth/logout` | Cerrar sesión |
| POST | `/auth/verify-email` | Confirmar email |
| POST | `/auth/forgot-password` | Solicitar recuperación |
| POST | `/auth/reset-password` | Restablecer contraseña |
| GET | `/users/me` | Perfil del usuario autenticado |
| GET | `/users` | Listar usuarios (admin) |
| PATCH | `/users/{id}` | Editar usuario (admin) |
| GET | `/roles` | Listar roles |
| POST | `/roles` | Crear rol (admin) |
| PATCH | `/roles/{id}` | Editar rol (admin) |
| GET | `/sessions` | Sesiones activas |
| DELETE | `/sessions/{id}` | Revocar sesión |
| POST | `/internal/verify-token` | Validar token (interno) |
| GET | `/health` | Health check |

## Migraciones

```bash
# Aplicar migraciones (dentro del contenedor)
docker compose exec app alembic upgrade head

# Crear nueva migración
docker compose exec app alembic revision --autogenerate -m "descripcion"
```

## Tests

```bash
# Requiere PostgreSQL disponible (usar docker compose up -d db)
pip install -r requirements.txt
pytest tests/ -v
```

## Estructura del proyecto

```
app/
├── main.py                  # FastAPI app factory
├── core/                    # Config, security, rate limit, dependencies
├── models/                  # SQLAlchemy models
├── schemas/                 # Pydantic schemas (validación + serialización)
├── routers/                 # Endpoints
├── services/                # Lógica de negocio
│   └── email/               # Email provider (abstracto + Resend)
└── db/                      # Engine + seed data
alembic/                     # Migraciones
tests/                       # Tests con pytest
```
