# Student Application Management System (SAMS)

A modern, secure, and responsive web application that simplifies student applications and administrative review through a centralized platform.

SAMS began as an independent, self-initiated learning project inspired by CS50's Flask lecture. What started as a hands-on experiment to explore Flask, SQLite, and web development gradually evolved into a comprehensive, publicly deployed full-stack web application.
## Live Demo

**[Launch SAMS](https://skyfall016.pythonanywhere.com)**

SAMS is deployed on PythonAnywhere using Flask, SQLite,
and a production WSGI server with HTTPS enabled.

Visitors can register a student account, submit applications,
and track their application status.

Please use fictional information for demonstration purposes.

## Overview

SAMS enables students to submit, manage and track academic applications while providing administrators with a dedicated workspace to review applications and make admission decisions.

The system emphasizes simplicity, usability, data integrity and secure access control.

## Features

### Student workspace

- Account registration and authentication
- Personalized student dashboard
- Application submission with unique application IDs
- Application editing and withdrawal before review
- Application status tracking
- Application statistics
- Private access to personal application records

### Administrator workspace

- Role-based administrative access
- Centralized application dashboard
- Application statistics and summaries
- Search by applicant name, username or application ID
- Filtering by programme and application status
- Dedicated application review pages
- Controlled approval and rejection workflow

### User interface

- Minimal and responsive design
- Light and Graphite dark themes
- Persistent theme preferences
- Mobile-friendly navigation
- Password visibility controls
- Status indicators
- Custom error pages

### Security

- Secure password hashing
- Role-based access control
- Application ownership verification
- CSRF protection
- Parameterized SQL queries
- Server-side input validation
- Login and registration rate limiting
- Session expiration
- Environment-based secret key configuration
- HTTP security headers
- Production HTTPS cookie configuration

## Screenshots

### Home — Light Mode

![Home Light](screenshots/home-light.png)

### Home — Dark Mode

![Home Dark](screenshots/home-dark.png)

### Authentication

![Login](screenshots/login.png)

### Student Dashboard

![Student Dashboard](screenshots/student-dashboard.png)

### Administrator Dashboard

![Admin Dashboard](screenshots/admin-dashboard.png)

### Application Review

![Application Review](screenshots/application-review.png)

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| Flask | Web application framework |
| SQLite | Relational database |
| Jinja2 | Server-side templating |
| HTML5 | Page structure |
| CSS3 | Styling and responsive design |
| JavaScript | Client-side interactions |
| Flask-WTF | CSRF protection |
| Flask-Limiter | Request rate limiting |
| python-dotenv | Environment configuration |
| pytest | Automated testing |
| pip-audit | Dependency vulnerability auditing |

## Application Lifecycle

Applications follow a controlled status workflow:

```text
Submitted
    |
    +----> Withdrawn
    |
    v
Under review
    |
    +----> Approved
    |
    +----> Rejected
```

Students can edit or withdraw applications while they remain in the Submitted state.

Once an administrator begins reviewing an application, student modifications are restricted.

Approved, Rejected and Withdrawn are terminal states.

## Project Structure

```text
Student_Application_Management_System/
|
|-- app.py
|-- database.py
|-- schema.sql
|-- create_admin.py
|-- seed_data.py
|-- clear_demo_data.py
|-- requirements.txt
|-- requirements-dev.txt
|-- .env.example
|-- .gitignore
|-- README.md
|
|-- static/
|   |-- styles.css
|   |-- theme.js
|   |-- auth.js
|   |-- navigation.js
|
|-- templates/
|   |-- layout.html
|   |-- home.html
|   |-- about.html
|   |-- login.html
|   |-- register.html
|   |-- student_dashboard.html
|   |-- admin_dashboard.html
|   |-- application_form.html
|   |-- review_application.html
|   |-- error.html
|
|-- tests/
    |-- conftest.py
    |-- test_app.py
```

The SQLite database is generated during initialization. Local databases and private environment configuration are excluded from version control.

## Local Installation

### 1. Prerequisites

- Python 3.10 or later
- pip
- A modern web browser

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate on Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

Activate on macOS or Linux:

```bash
source .venv/bin/activate
```

### 3. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file using `.env.example` as a reference.

Generate a secure secret key:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

Configure the environment:

```ini
SECRET_KEY=your_generated_secret_key
APP_ENV=development
```

Never publish the actual `.env` file.

### 5. Initialize the database

```bash
python database.py
```

### 6. Create an administrator account

```bash
python create_admin.py
```

Follow the terminal prompts to configure administrator credentials.

### 7. Start the application

```bash
python -m flask --app app run --debug
```

Open the following address in your browser:

```text
http://127.0.0.1:5000
```

Debug mode is intended exclusively for local development.

## Demonstration Data

SAMS includes utilities for generating fictional student accounts and application records.

Generate demonstration data:

```bash
python seed_data.py
```

Remove demonstration data:

```bash
python clear_demo_data.py
```

Demonstration accounts and shared demonstration credentials are intended exclusively for local testing.

## Automated Testing

Install development dependencies:

```bash
python -m pip install -r requirements-dev.txt
```

Run the automated test suite:

```bash
python -m pytest -v
```

The project includes 25 automated tests covering:

- Public routes
- Authentication
- Authorization
- Student application management
- Application ownership
- Administrator review workflows
- CSRF protection
- HTTP security headers

Tests use isolated temporary SQLite databases rather than the application's existing records.

Run a dependency vulnerability audit:

```bash
python -m pip_audit -r requirements.txt
```

## Production Considerations

Before public deployment:

- Configure a strong and persistent secret key.
- Enable the production environment.
- Use HTTPS.
- Disable Flask debug mode.
- Use a production WSGI server.
- Configure shared rate-limiting storage.
- Configure trusted reverse-proxy settings where applicable.
- Maintain persistent database storage and backups.
- Exclude demonstration accounts and private configuration files.

## Project Background

## Project Background

SAMS is an independent, self-initiated software development project inspired by CS50's Week 9 lecture on Flask.

Initially developed as a hands-on experiment to explore Flask, SQLite, and server-side web development, SAMS gradually evolved into a fully functional, secure, and publicly deployed web application.

The project reflects independent learning, practical experimentation, iterative development, and the application of software engineering principles beyond the lecture material.

## Project Status

Core functionality, interface development, security improvements and automated testing are complete.

Production deployment is in preparation.