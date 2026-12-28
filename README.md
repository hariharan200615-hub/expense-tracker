# Zen Tracker (Django)
Features: login, add/edit/delete, monthly budgets with alerts, category chart, search, CSV download.

## Run
1. Start MySQL (8.0+) or MariaDB (10.5+).
2. Create the database: run `database.sql` in MySQL Workbench or phpMyAdmin.
3. Open `.env` and set `DB_PASSWORD` (and `DB_USER` if it is not root).
4. Then:

       pip install -r requirements.txt
       python manage.py migrate
       python manage.py demo_data
       python manage.py runserver

Open http://127.0.0.1:8000. Demo login: demo / Demo@12345

**XAMPP users:** XAMPP ships MariaDB 10.4, which Django 5 rejects. Run `pip install "Django>=4.2,<5"` after step 4's first command (use Python 3.12 or older).
