from App.database import db
from .user import User

class Student (User):
    __tablename__ = "student"
    user_id = db.Column(db.Integer, db.ForeignKey("users.user_id"), primary_key=True)
   

    __mapper_args__ = {
        "polymorphic_identity": "student"
    }
    def __init__(self, username, password):
       super().__init__(username, password,role="student")

    def get_json(self):
        return{
            'student_id': self.student_id,
            'username': self.username
        }
    def createstudentProfile():
        pass
    def viewEmployerResponse():
        pass
    def viewShortlistedPositions():
        pass