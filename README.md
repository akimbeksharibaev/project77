# Certificate Management System (Lyceum)

Django-based web app for managing, tracking and analyzing student achievement certificates.

## Local setup (Windows, VS Code)

1. Create venv (already done if you followed along): `py -m venv venv`
2. Activate it: `venv\Scripts\activate`
3. Install dependencies: `pip install -r requirements.txt`
4. Copy environment file: `copy .env.example .env`
5. Run migrations: `python manage.py migrate`
6. Load starter data (subjects + groups): `python manage.py loaddata apps/certificates/fixtures/subjects.json apps/certificates/fixtures/groups.json`
7. Create an admin account: `python manage.py createsuperuser`
   - Note: this app uses **email + OTP login**, not passwords. You'll still be asked to set a password for `createsuperuser` (Django requires it), but you'll actually log in via the email OTP flow.
8. Run the server: `python manage.py runserver`
9. Open http://127.0.0.1:8000/auth/login/ and log in with the admin email you created.
   - In development, the OTP code is printed **in your terminal**, not sent by real email.

## Roles

- **SUPER_ADMIN** — full access, can delete certificates
- **EDITOR** — can create/edit their own certificates
- **VIEWER** — read-only

## Project structure

See `apps/` for the four Django apps: `authentication`, `certificates`, `analytics`, `reports`.
