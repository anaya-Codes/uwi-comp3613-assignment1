from App.database import db
from .user import User

class Employer (User):
    __tablename__ = "employer"
    user_id = db.Column(db.Integer, db.ForeignKey("users.user_id"), primary_key=True)
    company = db.Column(db.String(200), nullable=True)
    positions = db.relationship("InternshipPosition", back_populates="employer", cascade="all, delete-orphan")
    
    #Inheritance setup
    __mapper_args__ = {
        "polymorphic_identity": "employer"
    }
    def __init__(self, username, password):
       super().__init__(username, password,role="employer") #Calls parent constructor

    def get_json(self):
        return{
            'employeer_id': self.user_id,
            'username': self.username
        }
    # Create a new internship position associated with this employer
    def create_internship_position(self, *, title, start_date, end_date, company=None, is_available=True):
        from .internship_position import InternshipPosition  # local import avoids circulars
        pos = InternshipPosition(
            employer_id=self.user_id,
            title=title,
            start_date=start_date,
            end_date=end_date,
            company=company or self.company or "Unknown",
            is_available=is_available,
        )
        db.session.add(pos)
        return pos
    
    # Allow employer to accept or reject a student for a position
    def student_decision(self, position, *, student_id=None, accept: bool = True):
        if accept:
            position.selected_student_id = student_id
        else:
            position.selected_student_id = None
        position.update_availability()