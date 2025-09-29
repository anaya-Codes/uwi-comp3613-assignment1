import click, pytest, sys
from flask.cli import with_appcontext, AppGroup
from typing import Optional #for optional parameters
from App.database import db, get_migrate
from App.models import User
#from App.models import Student
from App.main import create_app
from App.controllers import ( create_user, get_all_users_json, get_all_users, initialize )
from App.models.staff import Staff
from App.models.student import Student
from App.models.internship_position import InternshipPosition
from App.models.shortlisted_students import ShortlistedStudent
from App.models.employer import Employer
from datetime import datetime

# This commands file allow you to create convenient CLI commands for testing controllers

app = create_app()
migrate = get_migrate(app)

# This command creates and initializes the database
@app.cli.command("init", help="Creates and initializes the database")
def init():
    initialize()
    print('[Internship System]: Database initialized with demo data!')

'''
User Commands---------------------------------------------------------------------------------------------------------
'''
user_cli = AppGroup('user', help='User object commands') 
#USER CREATE COMMAND+++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++
@user_cli.command("create", help="Creates a user")
@click.argument("username", default="rob")
@click.argument("password", default="robpass")
@click.option("--role", "-r",
              type=click.Choice(["user", "staff", "student", "employer"], case_sensitive=False),
              default="user",
              show_default=True,
              help="Role for the new user")
def create_user_command(username, password,role):
    create_user(username, password,role)
    print(f'[Internship System]: The user {username} sucessfully created with the role {role}!')

#USER LIST COMMAND+++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++
@user_cli.command("list", help="Lists all created users")
def list_user_command():
    print(f'[Internship System]:Here are the following users:')
    users = User.query.all()
    for user in users:
        print(f"ID: {user.user_id}, Username: {user.username}, Role: {user.role}")

app.cli.add_command(user_cli) 

'''
Staff Commands---------------------------------------------------------------------------------------------------------
'''
staff_cli = AppGroup('staff', help='Staff object commands')
#STAFF CLI FUNCTIONS+++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++

def _print_staff(staff_list):
    click.echo("\nStaff:")
    if not staff_list:
        click.echo("  (none)"); return
    for s in staff_list:
        click.echo(f"  [{s.user_id}] {s.username}")

def _print_positions(positions):
    click.echo("\nPositions:")
    if not positions:
        click.echo("  (none)"); return
    for p in positions:
        click.echo(f"  [{p.position_id}] {p.title} | employer_id={p.employer_id} | company={p.company}")

def _print_shortlist(rows):
    click.echo("\nCurrent Shortlist:")
    if not rows:
        click.echo("  (none)"); return
    for r in rows:
        _ = r.student
        click.echo(f"  - student_id={r.student_id} ({r.student.username if r.student else 'unknown'}) "
                   f"status={r.status} note={r.note or ''}")

def _print_available_students(students):
    click.echo("\nAvailable Students to Shortlist:")
    if not students:
        click.echo("  (none)"); return
    for s in students:
        click.echo(f"  [{s.user_id}] {s.username}")

def _get_all_staff():
    return db.session.query(Staff).order_by(Staff.user_id.asc()).all()

def _get_all_positions():
    return db.session.query(InternshipPosition).order_by(InternshipPosition.position_id.asc()).all()

def _get_shortlist_for_position(position_id: int):
    return (db.session.query(ShortlistedStudent)
            .filter_by(position_id=position_id)
            .order_by(ShortlistedStudent.id.asc())
            .all())

def _get_available_students_for_position(position_id: int):
    shortlisted_ids = {r.student_id for r in _get_shortlist_for_position(position_id)}
    q = db.session.query(Student).order_by(Student.user_id.asc())
    if shortlisted_ids:
        q = q.filter(~Student.user_id.in_(shortlisted_ids))
    return q.all()
#STAFF CLI FUNCTIONS END+++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++

#STAFF SHORTLIST STUDENT COMMAND+++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++
@staff_cli.command("shortlist_student", help="Pick a staff, then a position, then add one/many students to the shortlist")
@click.option("--staff-id", type=int, default=None, help="Preselect a staff id (optional)")
@click.option("--position-id", type=int, default=None, help="Preselect a position id (optional)")
@click.option("--note", default=None, help="Optional note to attach to each new shortlist entry")

def shortlist_student_cmd(staff_id: Optional[int], position_id: Optional[int], note: Optional[str]):
  #allows user to pick a staff, then a position, then add one/many students to the shortlist  
    staff_list = _get_all_staff()
    if not staff_list:
        click.echo("No staff users exist yet."); return
    if staff_id is None:
        _print_staff(staff_list)
        staff_id = click.prompt("\nEnter staff_id", type=int)

    staff = db.session.get(Staff, staff_id)
    if not staff:
        click.echo(f"Staff {staff_id} not found."); return
    click.echo(f"Selected staff: {staff.username} (id={staff.user_id})")

    positions = _get_all_positions()
    if not positions:
        click.echo("No positions exist yet."); return

    if position_id is None:
        _print_positions(positions)
        position_id = click.prompt("\nEnter position_id", type=int)

    pos = db.session.get(InternshipPosition, position_id)
    if not pos:
        click.echo(f"Position {position_id} not found."); return
    click.echo(f"Selected position: [{pos.position_id}] {pos.title} @ {pos.company}")

    current = _get_shortlist_for_position(position_id)
    _print_shortlist(current)

    available = _get_available_students_for_position(position_id)
    _print_available_students(available)
    if not available:
        click.echo("\nNo students available to add."); return

    raw = click.prompt(
        "\nEnter one or more student_ids to ADD (comma-separated), or press Enter to cancel",
        default="", show_default=False
    )
    if not raw.strip():
        click.echo("Cancelled."); return

    try:
        chosen_ids = [int(x.strip()) for x in raw.split(",") if x.strip()]
    except ValueError:
        click.echo("Invalid input. Provide integers separated by commas."); return

    available_ids = {s.user_id for s in available}
    to_add = [sid for sid in chosen_ids if sid in available_ids]
    skipped = [sid for sid in chosen_ids if sid not in available_ids]

    added = []
    for sid in to_add:
        try:
            entry, created = staff.shortlist_student(position_id=position_id, student_id=sid, note=note)
            added.append((sid, created))
        except ValueError as e:
            click.echo(str(e)); continue

    click.echo("\nSummary:")
    for sid, created in added:
        click.echo(f"  student_id={sid} -> {'ADDED' if created else 'ALREADY_SHORTLISTED'}")
    if skipped:
        click.echo(f"  skipped (not available for this position): {', '.join(map(str, skipped))}")

    click.echo("\nUpdated shortlist:")
    _print_shortlist(_get_shortlist_for_position(position_id))

#LIST STAFF COMMAND+++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++
@staff_cli.command("list", help="Lists all staff")
def list_user_command():
    staff_list = _get_all_staff()
    print(f'[Internship System]:Here are the following Staff:')
    for staff in staff_list:
        print(f"ID: {staff.user_id}, Username: {staff.username}")

app.cli.add_command(staff_cli)

'''
Shortlist Commands---------------------------------------------------------------------------------------------------------
'''
#DISPLAY SHORTLIST COMMAND+++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++
shortlist_cli = AppGroup("shortlist", help="Shortlist commands")
@shortlist_cli.command("display", help="Interactively display shortlist for a chosen position")
@click.option("--position-id", type=int, default=None, help="Optional: preselect a position id")
def display_shortlist_cmd(position_id: int):
    #allows user to pick a position, then display the shortlist for that position
    positions = db.session.query(InternshipPosition).order_by(InternshipPosition.position_id.asc()).all()
    if not positions:
        click.echo("No positions exist yet.")
        return

    if position_id is None:
        click.echo("\nAvailable Positions:")
        for p in positions:
            click.echo(f"  [{p.position_id}] {p.title} @ {p.company} (employer_id={p.employer_id})")

        position_id = click.prompt("\nEnter the position_id to display shortlist", type=int)

    pos = db.session.get(InternshipPosition, position_id)
    if not pos:
        click.echo(f"Position {position_id} not found.")
        return

    entries = ShortlistedStudent.displayShortlist(position_id)

    click.echo(f"\nShortlist for Position [{pos.position_id}] {pos.title} @ {pos.company}")

    if not entries:
        click.echo("  (none)")
        return

    for e in entries:
        s = e.student
        click.echo(
            f"  - student_id={e.student_id}, "
            f"username={s.username if s else 'unknown'}, "
            f"status={e.status}, "
            f"note={e.note or ''}"
        )
app.cli.add_command(shortlist_cli)

'''
Employer Commands---------------------------------------------------------------------------------------------------------
'''
employer_cli = AppGroup("employer", help="Employer actions")
#EMPLOYER CLI FUNCTIONS+++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++
def _print_employers(employers):
    click.echo("\nEmployers:")
    if not employers:
        click.echo("  (none)"); return
    for e in employers:
        click.echo(f"  [{e.user_id}] {e.username}  company={e.company or 'N/A'}")

def _print_positions(positions):
    click.echo("\nYour Positions:")
    if not positions:
        click.echo("  (none)"); return
    for p in positions:
        click.echo(f"  [{p.position_id}] {p.title}  {p.start_date}→{p.end_date}  available={p.is_available}")

def _print_shortlist(entries):
    click.echo("\nShortlist:")
    if not entries:
        click.echo("  (none)"); return
    for s in entries:
        stu = s.student
        click.echo(f"  - student_id={s.student_id} ({stu.username if stu else '?'})  "
                   f"status={s.status}  note={s.note or ''}")

def _employer_positions(employer_id: int):
    return (db.session.query(InternshipPosition)
            .filter_by(employer_id=employer_id)
            .order_by(InternshipPosition.position_id.asc())
            .all())

def _position_shortlist(position_id: int):
    return (db.session.query(ShortlistedStudent)
            .filter_by(position_id=position_id)
            .order_by(ShortlistedStudent.id.asc())
            .all())
#EMPLOYER CLI FUNCTIONS END+++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++

# EMPLOYER CREATE POSITION COMMAND+++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++
@employer_cli.command("create_position", help="Create an internship position")
@click.option("--employer-id", type=int, default=None, help="Preselect employer id (optional)")
@click.option("--title", default=None, help="Title (optional; will prompt if omitted)")
@click.option("--start", "start_str", default=None, help="Start date YYYY-MM-DD (optional; will prompt)")
@click.option("--end", "end_str", default=None, help="End date YYYY-MM-DD (optional; will prompt)")
@click.option("--company", default=None, help="Company override (optional)")

def employer_create_position(employer_id: Optional[int], title: Optional[str], start_str: Optional[str], end_str: Optional[str], company: Optional[str]):
    #allows user to pick an employer, then create a new internship position for that employer
    # pick employer
    emps = db.session.query(Employer).order_by(Employer.user_id.asc()).all()
    if not emps:
        click.echo("No employers exist."); return
    if employer_id is None:
        _print_employers(emps)
        employer_id = click.prompt("\nEnter employer_id", type=int)

    emp = db.session.get(Employer, employer_id)
    if not emp:
        click.echo(f"Employer {employer_id} not found."); return

    # gather fields
    title = title or click.prompt("Title")
    start_str = start_str or click.prompt("Start date (YYYY-MM-DD)")
    end_str = end_str or click.prompt("End date (YYYY-MM-DD)")

    try:
        start_date = datetime.strptime(start_str, "%Y-%m-%d").date()
        end_date   = datetime.strptime(end_str, "%Y-%m-%d").date()
    except ValueError:
        click.echo("Invalid date format; use YYYY-MM-DD."); return

    # CALL YOUR MODEL METHOD
    pos = emp.create_internship_position(
        title=title,
        start_date=start_date,
        end_date=end_date,
        company=company,  # if None, your method falls back to emp.company
        is_available=True,
    )
    db.session.commit()
    click.echo(f"Created position [{pos.position_id}] {pos.title}  {pos.start_date}→{pos.end_date}  company={pos.company}")

# EMPLOYER DECIDE(ACCEPT/REJECT) COMMAND+++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++
@employer_cli.command("decide", help="Accept/Reject a student from shortlist (adds optional note)")
@click.option("--employer-id", type=int, default=None, help="Preselect employer id (optional)")
@click.option("--position-id", type=int, default=None, help="Preselect position id (optional)")
@click.option("--student-id", type=int, default=None, help="Preselect student id (optional)")
@click.option("--accept/--reject", default=True, help="Decision (default: --accept)")
@click.option("--note", default=None, help="Optional note (for reject; prompt if accept)")
def employer_decide(employer_id: Optional[int], position_id: Optional[int], student_id: Optional[int], accept: bool, note: Optional[str]):
    #allows user to pick an employer, then a position, then accept/reject a student from the shortlist for that position
    emps = db.session.query(Employer).order_by(Employer.user_id.asc()).all()
    if not emps:
        click.echo("No employers exist."); return
    if employer_id is None:
        _print_employers(emps)
        employer_id = click.prompt("\nEnter employer_id", type=int)

    emp = db.session.get(Employer, employer_id)
    if not emp:
        click.echo(f"Employer {employer_id} not found."); return

    positions = _employer_positions(emp.user_id)
    if not positions:
        click.echo("You have no positions yet."); return
    if position_id is None:
        _print_positions(positions)
        position_id = click.prompt("\nEnter position_id", type=int)

    pos = db.session.get(InternshipPosition, position_id)
    if not pos or pos.employer_id != emp.user_id:
        click.echo("Position not found or not owned by this employer."); return

    entries = _position_shortlist(position_id)
    _print_shortlist(entries)
    if not entries:
        click.echo("No one is shortlisted for this position."); return
    if student_id is None:
        student_id = click.prompt("\nEnter student_id to decide on", type=int)

    entry = db.session.query(ShortlistedStudent)\
        .filter_by(position_id=position_id, student_id=student_id)\
        .one_or_none()
    if not entry:
        click.echo("That student is not on this position's shortlist."); return

    if accept and not note:
        note = click.prompt("\nEnter a note for this accepted student", default="")

    entry.status = "accepted" if accept else "rejected"
    entry.note = note

    emp.student_decision(pos, student_id=student_id, accept=accept)

    db.session.commit()
    click.echo(f"{'ACCEPTED' if accept else 'REJECTED'} student_id={student_id} for position [{pos.position_id}] {pos.title}")
    if note:
        click.echo(f"note: {note}")

app.cli.add_command(employer_cli)

'''
Student Commands---------------------------------------------------------------------------------------------------------
'''
student_cli = AppGroup("student", help="Student actions")
#STUDENT CLI FUNCTIONS+++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++
def _print_students(students):
    click.echo("\nStudents:")
    if not students:
        click.echo("  (none)"); return
    for s in students:
        click.echo(f"  [{s.user_id}] {s.username}")

def _print_feedback(rows):
    click.echo("\nEmployer Feedback:")
    if not rows:
        click.echo("  (none)")
        return
    for r in rows:
        click.echo(
            f"  - position_id={r['position_id']}, title={r['position_title']}, company={r['company']}\n"
            f"    employer={r['employer_username']}  status={r['status']}  note={r['note']}"
        )
# STUDENT VIEW FEEDBACK COMMAND+++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++
@student_cli.command("view_feedback", help="Interactively view employer feedback for a student")
@click.option("--student-id", type=int, default=None, help="Preselect student id (optional)")
@click.option("--status", type=click.Choice(["shortlisted", "accepted", "rejected"], case_sensitive=False), default=None,
              help="Filter by status (optional)")
def student_view_feedback(student_id: Optional[int], status: Optional[str]):
    #allows user to pick a student, then view that student's employer feedback, optionally filtered by status
    # choose student
    students = db.session.query(Student).order_by(Student.user_id.asc()).all()
    if not students:
        click.echo("No students exist yet."); return

    if student_id is None:
        _print_students(students)
        student_id = click.prompt("\nEnter student_id", type=int)

    stu = db.session.get(Student, student_id)
    if not stu:
        click.echo(f"Student {student_id} not found."); return

    # call the MODEL method
    rows = stu.view_employer_feedback(status=status.lower() if status else None)

    click.echo(f"\nStudent: {stu.username} (id={stu.user_id})")
    if status:
        click.echo(f"Filter: {status.lower()}")
    _print_feedback(rows)

# register the group
app.cli.add_command(student_cli)
#STUDENT CLI FUNCTIONS END+++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++
# -----------------------------------------------------------------------------
#-----------------------------------------------------------------------------#
#----------------------------END OF PROGRAM----------------------------------------#