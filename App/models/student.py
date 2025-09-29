from App.database import db
from .user import User
from App.models.shortlisted_students import ShortlistedStudent
from App.models.internship_position import InternshipPosition
from App.models.employer import Employer
from typing import Optional
from sqlalchemy.orm import joinedload

class Student (User):
    __tablename__ = "student"
    user_id = db.Column(db.Integer, db.ForeignKey("users.user_id"), primary_key=True)
    # Relationship to the ShortlistedStudent table
    shortlist_student = db.relationship("ShortlistedStudent", back_populates="student", cascade="all, delete-orphan")
    #Inheritance setup
    __mapper_args__ = {
        "polymorphic_identity": "student"
    }
    #calls parent constructor
    def __init__(self, username, password):
       super().__init__(username, password,role="student")

    def get_json(self):
        return{
            'student_id': self.user_id,
            'username': self.username
        }
    
    # View employer feedback for this student, optionally filtered by status
    def view_employer_feedback(self, status: Optional[str] = None):
            """
            Returns a list of dicts with employer feedback for this student,
            one per shortlisted position. Optionally filter by status:
            'shortlisted' | 'accepted' | 'rejected'
            """
            from App.models.shortlisted_students import ShortlistedStudent
            from App.models.internship_position import InternshipPosition
            from App.models.employer import Employer

            q = (db.session.query(ShortlistedStudent)
                .options(
                    joinedload(ShortlistedStudent.position)
                    .joinedload(InternshipPosition.employer)
                )
                .filter(ShortlistedStudent.student_id == self.user_id)
                .order_by(ShortlistedStudent.id.desc()))

            if status:
                q = q.filter(ShortlistedStudent.status == status)

            rows = q.all()
            results = []
            for r in rows:
                pos = r.position
                emp = pos.employer if pos else None
                results.append({
                    "position_id": pos.position_id if pos else None,
                    "position_title": pos.title if pos else None,
                    "company": pos.company if pos else None,
                    "employer_id": emp.user_id if emp else None,
                    "employer_username": emp.username if emp else None,
                    "status": r.status,
                    "note": r.note or "",
                })
            return results
