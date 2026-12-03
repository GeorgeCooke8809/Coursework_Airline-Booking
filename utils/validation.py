from models.base import with_session
from sqlalchemy.orm import Session

from models import AirportStaff, AirlineEmployee, Guest, Airport

import logging

LOGGER = logging.getLogger(__name__)

@with_session
def check_email_already_in_use(session: Session, email: str, ignore_id: int = None) -> bool:
    LOGGER.info("Checking if email is already in database...")
    for model, primary_key in ((AirlineEmployee, AirlineEmployee.airline_employee_id), (AirportStaff, AirportStaff.airport_staff_id), (Guest, Guest.guest_id)):
        user = (
            session.query(model)
            .filter(model.email == email)
            .filter(primary_key != ignore_id)
        ).first()

        if user != None:
            return True

    return False

@with_session
def check_airport_exists(session: Session, icao: str) -> bool:
    airport = (
        session.query(Airport)
        .filter(Airport.icao == icao)
    ).first()

    if airport == None:
        return False

    return True