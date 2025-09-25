from App.database import db
from .user import User

class Employer (User):
    __tablename__ = "employer"
    user_id = db.Column(db.Integer, db.ForeignKey("users.user_id"), primary_key=True)

    __mapper_args__ = {
        "polymorphic_identity": "employeer"
    }
    def __init__(self, username, password):
       super().__init__(username, password,role="employer")

    def get_json(self):
        return{
            'employeer_id': self.user_id,
            'username': self.username
        }
    def viewApplicantShortlist():
        pass
    def acceptRejectStudent():
        pass
    def addResponse():
        pass