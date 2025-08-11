import os
from flask import Flask, render_template, request, redirect, url_for, session, flash
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash
from pathlib import Path

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "dev-secret-change-me")
  # for demo only

DB_PATH = Path(__file__).parent / 'todo.db'

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    cur = conn.cursor()
    # users and todos tables
    cur.executescript('''
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password_hash TEXT NOT NULL
    );
    CREATE TABLE IF NOT EXISTS todos (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        title TEXT NOT NULL,
        done INTEGER NOT NULL DEFAULT 0,
        FOREIGN KEY(user_id) REFERENCES users(id)
    );
    ''')
    conn.commit()
    conn.close()

@app.before_first_request
def setup():
    init_db()

def current_user():
    if 'user_id' in session:
        conn = get_db()
        cur = conn.cursor()
        cur.execute('SELECT id, username FROM users WHERE id = ?', (session['user_id'],))
        user = cur.fetchone()
        conn.close()
        return user
    return None

@app.route('/')
def index():
    user = current_user()
    if not user:
        return redirect(url_for('login'))
    conn = get_db()
    cur = conn.cursor()
    cur.execute('SELECT * FROM todos WHERE user_id = ? ORDER BY id DESC', (user['id'],))
    items = cur.fetchall()
    conn.close()
    return render_template('todos.html', user=user, items=items)

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username'].strip()
        password = request.form['password']
        if not username or not password:
            flash('Please provide username and password.')
            return redirect(url_for('register'))
        pw_hash = generate_password_hash(password)
        try:
            conn = get_db()
            cur = conn.cursor()
            cur.execute('INSERT INTO users (username, password_hash) VALUES (?,?)', (username, pw_hash))
            conn.commit()
            conn.close()
            flash('Registration successful. Please log in.')
            return redirect(url_for('login'))
        except sqlite3.IntegrityError:
            flash('Username already taken.')
            return redirect(url_for('register'))
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username'].strip()
        password = request.form['password']
        conn = get_db()
        cur = conn.cursor()
        cur.execute('SELECT id, username, password_hash FROM users WHERE username = ?', (username,))
        user = cur.fetchone()
        conn.close()
        if user and check_password_hash(user['password_hash'], password):
            session['user_id'] = user['id']
            flash('Logged in successfully.')
            return redirect(url_for('index'))
        flash('Invalid username or password.')
        return redirect(url_for('login'))
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('Logged out.')
    return redirect(url_for('login'))

@app.route('/add', methods=['POST'])
def add():
    user = current_user()
    if not user:
        return redirect(url_for('login'))
    title = request.form.get('title','').strip()
    if title:
        conn = get_db()
        cur = conn.cursor()
        cur.execute('INSERT INTO todos (user_id, title, done) VALUES (?,?,0)', (user['id'], title))
        conn.commit()
        conn.close()
    return redirect(url_for('index'))

@app.route('/toggle/<int:todo_id>')
def toggle(todo_id):
    user = current_user()
    if not user:
        return redirect(url_for('login'))
    conn = get_db()
    cur = conn.cursor()
    # toggle only if belongs to user
    cur.execute('SELECT done FROM todos WHERE id = ? AND user_id = ?', (todo_id, user['id']))
    row = cur.fetchone()
    if row:
        new_done = 0 if row['done'] else 1
        cur.execute('UPDATE todos SET done = ? WHERE id = ? AND user_id = ?', (new_done, todo_id, user['id']))
        conn.commit()
    conn.close()
    return redirect(url_for('index'))

@app.route('/delete/<int:todo_id>')
def delete(todo_id):
    user = current_user()
    if not user:
        return redirect(url_for('login'))
    conn = get_db()
    cur = conn.cursor()
    cur.execute('DELETE FROM todos WHERE id = ? AND user_id = ?', (todo_id, user['id']))
    conn.commit()
    conn.close()
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True)
