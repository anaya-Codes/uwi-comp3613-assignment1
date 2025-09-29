from App.models.user import User
from App.models.staff import Staff
from App.models.student import Student
from App.models.employer import Employer
from App.controllers.user import create_user
from datetime import date
from App.database import db
from App.models.internship_position import InternshipPosition
from App.models.shortlisted_students import ShortlistedStudent

#-----------------------------------------------------------------------------#
#---------------------INITIALIZE DATABASE WITH SAMPLE DATA---------------------#
#-----------------------------------------------------------------------------#
def initialize():
    db.drop_all()
    db.create_all()

    def _ensure_user(username: str, password: str, role: str):
        create_user(username, password, role=role)
        return User.query.filter_by(username=username).first()

    # users
    alice   = _ensure_user("alice", "pass123", role="staff")
    bob     = _ensure_user("bob",   "pass123", role="staff")
    charlie = _ensure_user("charlie", "pass123", role="student")
    dana    = _ensure_user("dana",    "pass123", role="student")
    evan    = _ensure_user("evan",    "pass123", role="student")
    frank   = _ensure_user("frank", "pass123", role="employer")
    grace   = _ensure_user("grace", "pass123", role="employer")

    # set employer companies
    frank.company = "ACME Corp"
    grace.company = "Globex Ltd"
    db.session.commit()

    # sample intern positions
    pos1 = InternshipPosition(
        employer_id=frank.user_id, title="Data Analyst Intern",
        start_date=date(2025,10,1), end_date=date(2026,3,31),
        company="ACME Corp", is_available=True
    )
    pos2 = InternshipPosition(
        employer_id=frank.user_id, title="Software Engineer Intern",
        start_date=date(2025,10,15), end_date=date(2026,4,30),
        company="ACME Corp", is_available=True
    )
    pos3 = InternshipPosition(
        employer_id=grace.user_id, title="Marketing Intern",
        start_date=date(2025,11,1), end_date=date(2026,5,31),
        company="Globex Ltd", is_available=True
    )
    db.session.add_all([pos1, pos2, pos3])
    db.session.commit()

    # shortlist
    sl1 = ShortlistedStudent(position_id=pos1.position_id, student_id=charlie.user_id, status="accepted",  note="Strong SQL + portfolio")
    sl2 = ShortlistedStudent(position_id=pos1.position_id, student_id=dana.user_id,    status="rejected",  note="Schedule conflict")
    sl3 = ShortlistedStudent(position_id=pos2.position_id, student_id=evan.user_id,    status="shortlisted")
    sl4 = ShortlistedStudent(position_id=pos3.position_id, student_id=dana.user_id,    status="shortlisted")
    pos1.selected_student_id = charlie.user_id
    pos1.update_availability()
    pos2.update_availability()
    pos3.update_availability()

    db.session.add_all([sl1, sl2, sl3, sl4])
    db.session.commit()
