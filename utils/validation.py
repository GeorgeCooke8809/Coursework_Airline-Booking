from models.base import with_session
from sqlalchemy.orm import Session
from sqlalchemy import or_, true, false

from models import AirportStaff, AirlineEmployee, Guest, Airport

import logging

LOGGER = logging.getLogger(__name__)

object_table_names = {
    "guest": Guest,
    "staff": AirportStaff,
    "employee": AirlineEmployee
}

@with_session
def check_email_already_in_use(session: Session, email: str, ignore_id: int = None, table: str = None) -> bool:
    LOGGER.info("Checking if email is already in database...") # TODO: Add table for ignore otherwise there could (unlikely) be same email in id in other table
    for model, primary_key in ((AirlineEmployee, AirlineEmployee.airline_employee_id), (AirportStaff, AirportStaff.airport_staff_id), (Guest, Guest.guest_id)):
        if table == None:
            ignore_id_this_table = False
        elif model == object_table_names[table]:
            ignore_id_this_table = false() # This means DO ignore this table
        else:
            ignore_id_this_table = true() # This means DO NOT ignore this table

        user = (
            session.query(model)
            .filter(model.email == email)
            .filter(or_(primary_key != ignore_id, ignore_id_this_table))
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