# Contacts API

REST API for managing contacts built with **FastAPI** and **SQLAlchemy** (PostgreSQL).

## Tech Stack

- [FastAPI](https://fastapi.tiangolo.com/) — web framework
- [SQLAlchemy](https://www.sqlalchemy.org/) — ORM
- [PostgreSQL](https://www.postgresql.org/) — database
- [Pydantic](https://docs.pydantic.dev/) — data validation
- [Uvicorn](https://www.uvicorn.org/) — ASGI server

## Requirements

- Python 3.10+
- PostgreSQL running locally

## Setup

**1. Clone the repository and navigate to the project folder:**

```bash
git clone <repo-url>
cd UMT-pythonweb-hw-08
```

**2. Create and activate a virtual environment:**

```bash
python3 -m venv venv
source venv/bin/activate
```

**3. Install dependencies:**

```bash
pip install -r requirements.txt
```

**4. Configure environment variables:**

Create a `.env` file in the project root:

```env
DATABASE_URL=postgresql://<user>:<password>@localhost:5432/<db_name>
```

**5. Run the server:**

```bash
uvicorn main:app --reload
```

The database tables are created automatically on first startup.

## API Endpoints

Base URL: `http://127.0.0.1:8000`

| Method   | Endpoint                | Description                              |
|----------|-------------------------|------------------------------------------|
| `POST`   | `/contacts/`            | Create a new contact                     |
| `GET`    | `/contacts/`            | Get all contacts (supports search)       |
| `GET`    | `/contacts/birthdays`   | Get contacts with birthdays in 7 days    |
| `GET`    | `/contacts/{id}`        | Get a contact by ID                      |
| `PUT`    | `/contacts/{id}`        | Update a contact                         |
| `DELETE` | `/contacts/{id}`        | Delete a contact                         |

### Search (Query Parameters)

`GET /contacts/?first_name=John&last_name=Doe&email=example`

All parameters are optional and can be combined.

## Contact Fields

| Field           | Type     | Required | Description          |
|-----------------|----------|----------|----------------------|
| `first_name`    | string   | yes      | First name           |
| `last_name`     | string   | yes      | Last name            |
| `email`         | string   | yes      | Email address        |
| `phone`         | string   | yes      | Phone number         |
| `birthday`      | date     | yes      | Birthday (YYYY-MM-DD)|
| `additional_info` | string | no       | Additional notes     |

## Documentation

Interactive Swagger UI is available at:

```
http://127.0.0.1:8000/docs
```

ReDoc is available at:

```
http://127.0.0.1:8000/redoc
```
