"""Router for contacts CRUD endpoints."""

from datetime import date
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import or_
from sqlalchemy.orm import Session

from database import get_db
from models import Contact
from schemas import ContactCreate, ContactResponse, ContactUpdate

router = APIRouter(prefix="/contacts", tags=["contacts"])

_LIKE_ESCAPE_CHAR = "\\"


def _escape_like(value: str) -> str:
    """Escape SQL LIKE/ILIKE special characters in a search term."""
    return (
        value
        .replace(_LIKE_ESCAPE_CHAR, _LIKE_ESCAPE_CHAR * 2)
        .replace("%", f"{_LIKE_ESCAPE_CHAR}%")
        .replace("_", f"{_LIKE_ESCAPE_CHAR}_")
    )


@router.post(
    "/", response_model=ContactResponse, status_code=status.HTTP_201_CREATED
)
def create_contact(body: ContactCreate, db: Session = Depends(get_db)):
    """Create a new contact."""
    existing = db.query(Contact).filter(Contact.email == body.email).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Contact with this email already exists",
        )
    contact = Contact(**body.model_dump())
    db.add(contact)
    db.commit()
    db.refresh(contact)
    return contact


_NOT_FOUND = {
    404: {
        "description": "Contact not found",
        "content": {
            "application/json": {
                "example": {"detail": "Contact not found"}
            }
        },
    }
}


@router.get("/", response_model=List[ContactResponse])
def get_contacts(
    first_name: Optional[str] = Query(None),
    last_name: Optional[str] = Query(None),
    email: Optional[str] = Query(None),
    db: Session = Depends(get_db),
):
    """
    Return all contacts, optionally filtered by first_name, last_name or email.
    """
    query = db.query(Contact)
    filters = []
    if first_name:
        filters.append(
            Contact.first_name.ilike(
                f"%{_escape_like(first_name)}%", escape=_LIKE_ESCAPE_CHAR
            )
        )
    if last_name:
        filters.append(
            Contact.last_name.ilike(
                f"%{_escape_like(last_name)}%", escape=_LIKE_ESCAPE_CHAR
            )
        )
    if email:
        filters.append(
            Contact.email.ilike(
                f"%{_escape_like(email)}%", escape=_LIKE_ESCAPE_CHAR
            )
        )
    if filters:
        query = query.filter(or_(*filters))
    return query.all()


@router.get("/birthdays", response_model=List[ContactResponse])
def get_upcoming_birthdays(db: Session = Depends(get_db)):
    """Return contacts whose birthday falls within the next 7 days."""
    today = date.today()
    upcoming = []
    contacts = db.query(Contact).all()
    for contact in contacts:
        birthday_this_year = contact.birthday.replace(year=today.year)
        if birthday_this_year < today:
            birthday_this_year = contact.birthday.replace(year=today.year + 1)
        if 0 <= (birthday_this_year - today).days <= 7:
            upcoming.append(contact)
    return upcoming


@router.get(
    "/{contact_id}", response_model=ContactResponse, responses=_NOT_FOUND
)
def get_contact(contact_id: int, db: Session = Depends(get_db)):
    """Return a single contact by ID."""
    contact = db.query(Contact).filter(Contact.id == contact_id).first()
    if not contact:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Contact not found"
        )
    return contact


@router.put(
    "/{contact_id}", response_model=ContactResponse, responses=_NOT_FOUND
)
def update_contact(
    contact_id: int, body: ContactUpdate, db: Session = Depends(get_db)
):
    """Update an existing contact by ID."""
    contact = db.query(Contact).filter(Contact.id == contact_id).first()
    if not contact:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Contact not found"
        )
    update_data = body.model_dump(exclude_unset=True)
    if "email" in update_data and update_data["email"] != contact.email:
        existing = (
            db.query(Contact)
            .filter(Contact.email == update_data["email"])
            .first()
        )
        if existing:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Contact with this email already exists",
            )
    for field, value in update_data.items():
        setattr(contact, field, value)
    db.commit()
    db.refresh(contact)
    return contact


@router.delete(
    "/{contact_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    responses=_NOT_FOUND,
)
def delete_contact(contact_id: int, db: Session = Depends(get_db)):
    """Delete a contact by ID."""
    contact = db.query(Contact).filter(Contact.id == contact_id).first()
    if not contact:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Contact not found"
        )
    db.delete(contact)
    db.commit()
