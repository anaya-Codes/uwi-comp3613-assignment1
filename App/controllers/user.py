from App.models.user import User
from App.models.staff import Staff
from App.models.student import Student
from App.models.employer import Employer
from App.database import db

ALLOWED_ROLES = {"user", "staff", "student", "employer"}

#create_user updated to handle different user roles and implement inheritance

def create_user(username, password,role="user"):
    roleGiven = (role or "user").strip().lower()
    #Confirm role is valid
    if roleGiven not in ALLOWED_ROLES:
        raise ValueError(f"Invalid role '{role}'. Choose from: {', '.join(ALLOWED_ROLES)}")

    if roleGiven == "staff":
        obj = Staff(username=username, password=password)
    elif roleGiven == "student":
        obj = Student(username=username, password=password)
    elif roleGiven == "employer":
        obj = Employer(username=username, password=password)
    else:
        obj = User(username=username, password=password, role="user")
    db.session.add(obj)
    db.session.commit()
    return  obj

def get_user_by_username(username):
    result = db.session.execute(db.select(User).filter_by(username=username))
    return result.scalar_one_or_none()

def get_user(id):
    return db.session.get(User, id)

def get_all_users():
    return db.session.scalars(db.select(User)).all()

def get_all_users_json():
    users = get_all_users()
    if not users:
        return []
    users = [user.get_json() for user in users]
    return users

def update_user(id, username):
    user = get_user(id)
    if user:
        user.username = username
        # user is already in the session; no need to re-add
        db.session.commit()
        return True
    return None
