from datetime import date
from App.database import db

class InternshipPosition(db.Model):
    __tablename__ = "internship_positions"

    # Primary Key
    position_id = db.Column(db.Integer, primary_key=True)
    employer_id = db.Column(db.Integer, db.ForeignKey("employer.user_id"), nullable=False)
    selected_student_id = db.Column(db.Integer, db.ForeignKey("student.user_id"), nullable=True)

    title = db.Column(db.String(200), nullable=False)
    start_date = db.Column(db.Date, nullable=False)
    end_date = db.Column(db.Date, nullable=False)
    company = db.Column(db.String(200), nullable=False)
    is_available = db.Column(db.Boolean, nullable=False, default=True)

    # Relationships
    # Employer-InternshipPosition relationship established via employer_id foreign key
    employer = db.relationship("Employer", back_populates="positions")
    # Student-InternshipPosition relationship established via selected_student_id foreign key
    shortlist = db.relationship("ShortlistedStudent", back_populates="position", cascade="all, delete-orphan")
    

    def __init__(self, *, employer_id, title, start_date, end_date, company, is_available=True):
        self.employer_id = employer_id
        self.title = title
        self.start_date = start_date
        self.end_date = end_date
        self.company = company
        self.is_available = is_available
        
    # Update availability based on whether a student has been selected and the end date
    def update_availability(self):
        today = date.today()
        self.is_available = (self.selected_student_id is None) and (self.end_date >= today)

    def get_json(self):
        return {
            "position_id": self.position_id,
            "employer_id": self.employer_id,
            "title": self.title,
            "start_date": self.start_date.isoformat(),
            "end_date": self.end_date.isoformat(),
            "company": self.company,
            "is_available": self.is_available,
            "selected_student_id": self.selected_student_id,
        }
