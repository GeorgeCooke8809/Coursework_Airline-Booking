from models.base import with_session
from sqlalchemy.orm import Session
from sqlalchemy import func

from models import Guest, AirlineEmployee, AirportStaff

from utils import (
    check_email_already_in_use,
    InvalidNameException,
    InvalidPhoneException,
    InvalidEmailException,
    InvalidPasswordException,
    ExistenceException
)

import logging
import re

LOGGER = logging.getLogger(__name__)

@with_session
def get_all_guest_users(Session: Session) -> list[tuple[int, str, str]]:
    """Gets and returns a list of all the guest users. Ordered by surname, first name, id

    ## Return:
        [
            (
                <guest_id>: int,
                <guest_first_name>: str,
                <guest_last_name>: str,
                <guest_email>: str
            )
        ]
    
    ## Arguments:
        Session (Session): The database session automatically provided by @with_session
    """
    LOGGER.info("Getting all guest users...")

    guests = Session.query(Guest).order_by(Guest.last_name, Guest.first_name, Guest.guest_id).all()

    to_return = []

    for guest in guests:
        to_return.append((
            guest.guest_id,
            guest.first_name,
            guest.last_name,
            guest.email
        ))

    return to_return

@with_session
def get_guest_details(Session: Session, guest_id: int, caller_type: str) -> dict:
    """Gets and returns the details for the given guest. Used in the guest profile page and customer support rep portal. Raises an exception if guest does not exist or if aller type is not guest, admin, or customer support rep

    ## Return Format:
        {
            "firstName": <first_name>: str,
            "lastName": <last_name>: str,
            "email": <email>: str,
            "phone": <phone_number>: str,
            "password" <password>: str - only sent if caller type is admin or customer support rep
        }

    ## Args:
        Session (Session): The database session automatically provided by @with_session
        guest_id (int): The ID of the guest to retrieve the details from
        caller_type (str): The user type requesting the details.
    """
    LOGGER.info("Getting guest details...")
    LOGGER.debug(f"{guest_id = }, {caller_type = }")

    if caller_type not in ["admin", "guest", "support"]:
        LOGGER.error("Caller type is invalid")
        raise Exception

    guest = (
        Session.query(Guest)
        .filter(Guest.guest_id == guest_id)
    ).first()

    if guest is None:
        LOGGER.error("Guest does not exist")
        raise ExistenceException

    to_return = {
        "firstName": guest.first_name,
        "lastName": guest.last_name,
        "email": guest.email,
        "phone": guest.phone,    
    }

    if caller_type in ["admin", "support"]:
        to_return.update({"password": guest.password})

    LOGGER.debug(f"{to_return = }")
    
    return to_return

@with_session
def get_guest_support_representative(Session: Session, guest_id: int) -> dict:
    """Gets the details of the customer support representative for the given guest

    ## Return Format:
        {
            "id": <airline_employee_id>: int,
            "firstName": <first_name>: str,
            "lastName": <last_name>: str,
            "phoneNo": <phone_number>: str
        }

    Args:
        Session (Session): The database session automatically provided by @with_session
        guest_id (int): The ID of the guest to get the customer support rep of
    """
    LOGGER.info("Getting guest customer support representative")
    LOGGER.debug(f"{guest_id = }")

    guest = (
        Session.query(Guest)
        .filter(Guest.guest_id == guest_id)
    ).first()

    if guest is None:
        LOGGER.error("Guest does not exit")
        raise ExistenceException

    representative = (
        Session.query(AirlineEmployee)
        .filter(AirlineEmployee.airline_employee_id == guest.airline_employee_id)
    ).first()

    return {
        "id": representative.airline_employee_id,
        "firstName": representative.first_name,
        "lastName": representative.last_name,
        "phoneNo": representative.phone
    }

@with_session
def add_guest(Session: Session, first_name: str, last_name: str, email: str, phone: str, password: str) -> None:
    """Adds a new guest record. Raises an exception if the email is already used in guest, airline employees, or airport staff tables. Also raises exception if email or password is invalid format. Airline employee is assigned based on which has the fewest guests assigned

    Args:
        Session (Session): The database session automatically provided by @with_session
        first_name (str): The first name of the new guest.
        last_name (str): The last name of the new guest.
        email (str): The email of the new guest.
        phone (str): The phone number of the new guest.
        password (str): The password of the new guest.
    """
    LOGGER.info("Adding new guest...")
    LOGGER.debug(f"{first_name = }, {last_name = }, {email = }, {phone = }")

    # * Validation

    if (
        type(first_name) != str
        or (type(last_name) != str and last_name is not None)
        or len(first_name) > 34
        or len(first_name) < 1
        or len(last_name) > 34
    ):
        LOGGER.error(f"An invalid name has been inputted {first_name = }, {last_name = }")
        raise InvalidNameException
    
    if type(phone) != str:
        LOGGER.error("Phone number is of the wrong data type")
        raise InvalidPhoneException
    
    phone = phone.replace(" ", "") # Remove any spaces added to phone number

    if not phone.isnumeric():
        LOGGER.error("A non-numeric phone number was given")
        raise InvalidPhoneException

    if len(phone) > 14:
        LOGGER.error("The phone number given was too long")
        raise InvalidPhoneException

    pattern = re.compile(r"(^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$)")
    if pattern.match(email) == None or len(email) > 124:
        LOGGER.error("Email is invalid format")
        raise InvalidEmailException

    if check_email_already_in_use(Session, email):
        LOGGER.error("The email is already in use")
        raise InvalidEmailException

    if password == None or type(password) != str or password == "":
        LOGGER.error("Invalid password was given")
        raise InvalidPasswordException

    # * Processing

    airline_employee = (
        Session.query(AirlineEmployee)
        .outerjoin(AirlineEmployee.guests)
        .filter(AirlineEmployee.employee_type == "support")
        .group_by(AirlineEmployee.airline_employee_id)
        .order_by(func.count(Guest.guest_id))
    ).first()

    if airline_employee is None:
        LOGGER.error("There are no active customer support representatives, cannot assign one to guest. Failing.")
        raise ExistenceException

    new_guest = Guest(customer_support_rep=airline_employee, first_name=first_name, last_name=last_name, email=email, phone=phone, password=password)

    Session.add(new_guest)

    LOGGER.info("Successfully added new guest")
    

@with_session
def edit_guest(session: Session, guest_id: int, airline_employee_id: int = None, first_name: str = None, last_name: str = None, email: str = None, phone: str = None, password: str = None) -> None:
    """Edits the details of the given guest. Raises an exception if the email is already used in guest, airline employees, or airport staff tables. Also raises exception if email or password is invalid format or if airline employee does not exist.

    Args:
        Session (Session): The database session automatically provided by @with_session
        guest_id (int): The ID of the guest to be edited
        airline_employee_id (int, optional): The ID of the new airline employee assigned the guest. Defaults to None.
        first_name (str, optional): The new first name of the guest. Defaults to None.
        last_name (str, optional): The new last name of the guest. Defaults to None.
        email (str, optional): The new email of the guest. Defaults to None.
        phone (str, optional): The new phone number of the guest. Defaults to None.
        password (str, optional): The new password of the guest. Defaults to None.
    """
    LOGGER.info("Editing guest...")
    LOGGER.debug(f"{guest_id = }, {airline_employee_id = }, {first_name = }, {last_name = }, {email = }, {phone = }, {password = }")

    guest = (
        session.query(Guest)
        .filter(Guest.guest_id == guest_id)
    ).first()

    if guest is None:
        LOGGER.error("Guest does not exist to edit")
        raise ExistenceException

    if airline_employee_id is not None:
        airline_employee = (
            session.query(AirlineEmployee)
            .filter(AirlineEmployee.employee_type == "support")
            .filter(AirlineEmployee.airline_employee_id == airline_employee_id)
        ).first()

        if airline_employee is None:
            LOGGER.error("Airline employee does not exist or is of the wrong type")
            raise ExistenceException

        guest.customer_support_rep = airline_employee

    if first_name is not None:
        if type(first_name) != str or len(first_name) > 34 or first_name == "":
            LOGGER.error("First name given is invalid")
            raise InvalidNameException

        guest.first_name = first_name

    if last_name is not None:
        if type(last_name) != str or len(last_name) > 34:
            LOGGER.error("Last name given is invalid")
            raise InvalidNameException

        guest.last_name = last_name

    if email is not None:
        if type(email) != str:
            LOGGER.error("Email is of the wrong data type")
            raise InvalidEmailException

        pattern = re.compile(r"(^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$)")
        if pattern.match(email) == None or len(email) > 124:
            LOGGER.error("Email is invalid format")
            raise InvalidEmailException

        if check_email_already_in_use(session, email, guest_id, "guest"):
            LOGGER.error("The email given is already in use")
            raise InvalidEmailException

        guest.email = email

    if phone is not None:
        if type(phone) != str:
            LOGGER.error("Phone number is of the wrong data type")
            raise InvalidPhoneException
        
        phone = phone.replace(" ", "") # Remove any spaces added to phone number
    
        if not phone.isnumeric():
            LOGGER.error("A non-numeric phone number was given")
            raise InvalidPhoneException
    
        if len(phone) > 14:
            LOGGER.error("The phone number given was too long")
            raise InvalidPhoneException

        guest.phone = phone

    if password is not None:
        if type(password) != str or password == "":
            LOGGER.error("Invalid password was given")
            raise InvalidPasswordException

        guest.password = password

@with_session
def delete_guest(Session: Session, guest_id: int) -> None:
    """Deletes the given guest from the database and nullifies the guest_id of any companions assigned to them

    Args:
        Session (Session): The database session automatically provided by @with_session
        guest_id (int): The ID of the guest to delete
    """

    LOGGER.info("Deleting guest...")
    LOGGER.debug(f"{guest_id = }")

    guest = (
        Session.query(Guest)
        .filter(Guest.guest_id == guest_id)
    ).first()

    if guest is None:
        LOGGER.error("Guest does not exist")
        raise ExistenceException

    companions = guest.companions
    
    for companion in companions: companion.guest = None

    Session.delete(guest)