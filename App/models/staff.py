from App.database import db
from App.models.internship_position import InternshipPosition
from App.models.shortlisted_students import ShortlistedStudent
from sqlalchemy.exc import IntegrityError
from .user import User
from typing import Optional

class Staff (User):
    __tablename__ = "staff"
    user_id = db.Column(db.Integer, db.ForeignKey("users.user_id"), primary_key=True)
    
    #Inheritance, Staff is a child of User
    __mapper_args__ = {
        "polymorphic_identity": "staff"
    }
    #calls parent constructor
    def __init__(self, username, password):
       super().__init__(username, password,role="staff")

    def get_json(self):
        return{
            'staff_id': self.user_id,
            'username': self.username
        }
    # Shortlist a student for a position, with optional note
    def shortlist_student(self, position_id: int, student_id: int, note: Optional[str] = None):
        pos = db.session.get(InternshipPosition, position_id)
        if not pos:
            raise ValueError(f"Position {position_id} not found")

        # check if already shortlisted
        existing = db.session.query(ShortlistedStudent).filter_by(
            position_id=position_id, student_id=student_id
        ).one_or_none()

        if existing:
            return existing, False
        
        # not yet shortlisted; create new entry

        row = ShortlistedStudent(
            position_id=position_id,
            student_id=student_id,
            note=note,
            status="shortlisted",
        )
        db.session.add(row)
        try:
            db.session.commit()
        
        except IntegrityError:
            db.session.rollback()

            # unique constraint or FK blew up; re-check and return consistently
            existing = db.session.query(ShortlistedStudent).filter_by(
                position_id=position_id, student_id=student_id
            ).one_or_none()
            if existing:
                return existing, False
            raise
        return row, True

    # Return all shortlist entries for a position (oldest first).
    def shortlist_for_position(self, position_id: int):
        from App.models.shortlisted_students import ShortlistedStudent
        return (db.session.query(ShortlistedStudent)
                .filter_by(position_id=position_id)
                .order_by(ShortlistedStudent.id.asc())
                .all())

    # Return a list of students not yet shortlisted for this position.
    def available_students_for_position(self, position_id: int):
        from App.models.student import Student
        shortlisted_ids = {r.student_id for r in self.shortlist_for_position(position_id)}
        q = db.session.query(Student).order_by(Student.user_id.asc())
        if shortlisted_ids:
            q = q.filter(~Student.user_id.in_(shortlisted_ids))
        return q.all()