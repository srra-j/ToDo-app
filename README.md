ToDo - Simple Flask To-Do app with authentication
------------------------------------------------
Run locally:
1. Create a virtualenv: python -m venv venv
2. Activate it: source venv/bin/activate  (macOS/Linux) or venv\Scripts\activate (Windows)
3. Install: pip install -r requirements.txt
4. Run: export FLASK_APP=app.py; flask run  (or on Windows: set FLASK_APP=app.py & flask run)
5. Open http://127.0.0.1:5000 in your browser.

Notes:
- This is a minimal example for demonstration / learning purposes.
- Passwords are stored hashed using Werkzeug.
- Data is stored in a local SQLite database file `todo.db`.
