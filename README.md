# POS Taquería Hornito's — Base de Datos + API

Sistema de Punto de Venta (POS) contenerizado con **Docker**, utilizando **PostgreSQL** como base de datos relacional y **FastAPI (Python)** como API REST.

## Tecnologías Utilizadas
* **Base de Datos:** PostgreSQL 15
* **API:** FastAPI + Uvicorn + Psycopg2
* **Contenedores:** Docker y Docker Compose
* **Documentación interactiva:** Swagger UI (`/docs`)

## Estructura del Proyecto
```text
pos-taqueria/
├── docker-compose.yml
├── README.md
├── db/
│   └── init.sql          # Creación de 5 tablas, FKs y datos de prueba
└── api/
    ├── Dockerfile
    ├── requirements.txt
    └── main.py           # CRUD de productos + 10 consultas SQL clave
```
## Cómo ejecutar el proyecto
1. Clonar el repositorio:
   ```bash
   git clone [https://github.com/candidoglz/pos-taqueria-hornitos.git](https://github.com/candidoglz/pos-taqueria-hornitos.git)
   cd pos-taqueria-hornitos