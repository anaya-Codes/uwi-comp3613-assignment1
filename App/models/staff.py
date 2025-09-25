from App.database import db
from .user import User

class Staff (User):
    __tablename__ = "staff"
    user_id = db.Column(db.Integer, db.ForeignKey("users.user_id"), primary_key=True)
    
    #Inheritance, Staff is a child of User
    __mapper_args__ = {
        "polymorphic_identity": "staff"
    }

    def __init__(self, username, password):
       super().__init__(username, password,role="staff")

    def get_json(self):
        return{
            'staff_id': self.user_id,
            'username': self.username
        }
    def viewInternshipPosition():
        pass
    def viewStudentProfiles():
        pass
    def shortlistStudent():
        pass