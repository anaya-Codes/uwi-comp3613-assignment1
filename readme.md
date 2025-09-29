# Internship Platform

> **Note:** This application is CLI-focused. All features and workflows are accessed via the command line—there is no web interface or UI available when running the development server.

## 🚀 Quick Start (CLI)

Follow these steps to get started quickly:

1. **Install dependencies**
   ```sh
   pip install -r requirements.txt
   ```
2. **Initialize the database with demo data**
   ```sh
   flask init
   ```
3. **Create a user** (example: student)
   ```sh
   flask user create teststudent testpass -r student
   ```
4. **List all users**
   ```sh
   flask user list
   ```
5. **Try other CLI commands**
   - Shortlist a student for a position:
     ```sh
     flask staff shortlist_student
     ```
   - View shortlisted students:
     ```sh
     flask shortlist display
     ```
   - View employer feedback for a student:
     ```sh
     flask student view_feedback --student-id 1
     ```
6. **Run all tests**
   ```sh
   pytest
   ```

---

## Project CLI Commands

All commands are implemented in `wsgi.py` and call into controllers/models to keep MVC clean.

Tip: Run `flask --help` and `flask <group> --help` for options.

### User Management

Create and list users by role:

```sh
# Create a user (role: user|staff|student|employer)
flask user create <username> <password> -r <role>

# List all users
flask user list
```

**Examples:**

```sh
flask user create alex s3cret -r student
flask user create acmeadmin admin123 -r employer
```

### Staff

Shortlist students for a position (interactive) and list staff:

```sh
# Interactive: choose staff → choose position → see current shortlist → add student IDs
flask staff shortlist_student

# Optionally preselect values
flask staff shortlist_student --staff-id 1
flask staff shortlist_student --position-id 2
flask staff shortlist_student --staff-id 1 --position-id 2 --note "Top candidate"

# List staff accounts
flask staff list
```

**What it does:**

### Shortlist (View)

Display shortlisted students for a position:

```sh
# Interactive: pick a position to view
flask shortlist display

# Direct: pass the position id
flask shortlist display --position-id 1
```

Shows for each entry: `student_id`, `username`, `status` (shortlisted|accepted|rejected), and `note`.

### Employer

Create positions and accept/reject shortlisted students:

```sh
# Create a new position (interactive; prompts for employer, title, dates)
flask employer create_position

# With arguments
flask employer create_position --employer-id 3 --title "Data Intern" --start 2025-10-15 --end 2026-03-31 --company "ACME Corp"

# Accept/reject a student from the shortlist (interactive)
flask employer decide --accept
flask employer decide --reject

# Direct (skip prompts) and prompt for note on accept if omitted
flask employer decide --employer-id 3 --position-id 2 --student-id 5 --accept
flask employer decide --employer-id 3 --position-id 2 --student-id 6 --reject --note "Not a fit this term"
```

**What it does:**

### Student

View employer feedback (status + note) for a student:

```sh
# Interactive: pick a student to view feedback
flask student view_feedback

# Optionally filter by status
flask student view_feedback --status accepted
flask student view_feedback --student-id 5 --status rejected
```

Shows for each shortlisted position: `position_id`, `title`, `company`, `employer_username`, `status`, `note`.

## Testing

```sh
# Run user tests
flask test user

# Only unit / only integration
flask test user unit
flask test user int

# Run all tests
pytest

# Coverage
coverage report
coverage html  # outputs ./htmlcov
```

## 📝 Common CLI Commands

Run these from the project root directory:

- **Install dependencies:**
  ```sh
  pip install -r requirements.txt
  ```
- **Initialize database:**
  ```sh
  flask init
  ```
- **Create a user:**
  ```sh
  flask user create <username> <password> -r <role>
  ```
- **List all users:**
  ```sh
  flask user list
  ```
- **Shortlist students for a position:**
  ```sh
  flask staff shortlist_student
  ```
- **View shortlisted students:**
  ```sh
  flask shortlist display
  ```
- **Create a new position (employer):**
  ```sh
  flask employer create_position
  ```
- **Accept/reject a student (employer):**
  ```sh
  flask employer decide --accept
  flask employer decide --reject
  ```
- **View employer feedback for a student:**
  ```sh
  flask student view_feedback --student-id <id>
  ```
- **Run all tests:**
  ```sh
  pytest
  ```

---

[![Open in Gitpod](https://gitpod.io/button/open-in-gitpod.svg)](https://gitpod.io/#https://github.com/uwidcit/flaskmvc)
<a href="https://render.com/deploy?repo=https://github.com/uwidcit/flaskmvc">
<img src="https://render.com/images/deploy-to-render-button.svg" alt="Deploy to Render">
</a>

![Tests](https://github.com/uwidcit/flaskmvc/actions/workflows/dev.yml/badge.svg)

## Overview

This project is a Flask-based Internship Platform structured using the Model-View-Controller (MVC) pattern. It provides a robust backend for managing users, staff, students, employers, internship positions, and shortlisting workflows.

## Demo

## Dependencies

## Installation

Install dependencies:

```sh
pip install -r requirements.txt
```

## Configuration Management

**Never commit sensitive config (DB URLs, credentials, API keys).**

### Development

Edit `App/default_config.py` (uses SQLite by default):

```python
SQLALCHEMY_DATABASE_URI = "sqlite:///temp-database.db"
SECRET_KEY = "secret key"
JWT_ACCESS_TOKEN_EXPIRES = 7
ENV = "DEVELOPMENT"
```

`config.py` loads these in `load_config()` when `ENV=DEVELOPMENT`.

### Production

Set environment variables in your deployment platform (e.g., Render “Environment” tab).

## Running the Project

### Development

```sh
flask run
```

### Production (with Gunicorn)

```sh
gunicorn wsgi:app
```

## Database Initialization (Seeding Demo Data)

Run this once per fresh database (or to reset dev data):

```sh
flask init
```

This seeds:

- Data Analyst Intern (frank / ACME)
- Software Engineer Intern (frank / ACME)
- Marketing Intern (grace / Globex)
- Position 1: charlie (accepted, note set), dana (rejected)
- Position 2: evan (shortlisted)
- Position 3: dana (shortlisted)

## Database Migrations

If you change models, run:

```sh
flask db init   # first time only
flask db migrate
flask db upgrade
flask db --help
```

## Troubleshooting

### Views Returning 404

Ensure your new views are imported and included in `App/main.py`:

```python
from App.views import (
		user_views,
		index_views, # add new views here
)

views = [
		user_views,
		index_views,
		# add new views here
]
```

### GitHub Actions / Gitpod Workflow Updates

Enable “Workflows” permission in Gitpod → GitHub integrations (see `images/gitperms.png`).

### Database Issues

After model changes, run migrations (or in dev, `flask init` to drop/recreate seed data).

If you changed relationships/columns and see mapper errors, ensure both sides’ `back_populates` names match.

### Python 3.9 Typing

If you’re on Python 3.9, use `Optional[str]` instead of `str | None` in function annotations.

## Deploying

Click **Deploy to Render** above and set production environment variables in your Render project. Then initialize the database once in the shell:

```sh
flask init
```
