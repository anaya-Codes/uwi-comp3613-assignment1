from App.database import db


class ShortlistedStudent(db.Model):
    # Bridge table between Student and InternshipPosition
    __tablename__ = "shortlisted_students"

    id = db.Column(db.Integer, primary_key=True)
    position_id = db.Column(db.Integer, db.ForeignKey("internship_positions.position_id", ondelete="CASCADE"), nullable=False)
    student_id = db.Column(db.Integer, db.ForeignKey("student.user_id", ondelete="CASCADE"), nullable=False)

    status = db.Column(db.String(20), default="shortlisted")  # shortlisted | accepted | rejected
    note = db.Column(db.Text, nullable=True)

    #Relationships beteen Student and InternshipPosition
    position = db.relationship("InternshipPosition", back_populates="shortlist")
    student = db.relationship("Student", back_populates="shortlist_student")

    # Ensure a student can only be shortlisted once per position
    __table_args__ = (
        db.UniqueConstraint("position_id", "student_id", name="uq_shortlist"),
    )
    
    #Display all shortlisted students for a given position
    def displayShortlist(position_id: int):
        entries = (db.session.query(ShortlistedStudent)
                   .filter_by(position_id=position_id)
                   .order_by(ShortlistedStudent.id.asc())
                   .all())
        return entries