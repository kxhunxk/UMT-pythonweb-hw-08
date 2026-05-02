"""Contacts REST API application entry point."""

from fastapi import FastAPI
from fastapi.openapi.utils import get_openapi

from database import Base, engine
from routes import contacts

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Contacts API",
    description=(
        "REST API for managing contacts built with FastAPI and SQLAlchemy"
    ),
    version="1.0.0",
)

app.include_router(contacts.router)

_REMOVE_422 = {
    "/contacts/": ["get"],
    "/contacts/{contact_id}": ["get", "delete"],
}


def custom_openapi():
    """Build and cache a customised OpenAPI schema."""
    if app.openapi_schema:
        return app.openapi_schema

    schema = get_openapi(
        title=app.title,
        version=app.version,
        description=app.description,
        routes=app.routes,
    )

    for path, methods in _REMOVE_422.items():
        for method in methods:
            schema["paths"].get(path, {}).get(method, {}).get(
                "responses", {}
            ).pop("422", None)

    app.openapi_schema = schema
    return app.openapi_schema


app.openapi = custom_openapi
