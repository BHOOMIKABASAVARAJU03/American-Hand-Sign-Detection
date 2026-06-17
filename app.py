from flask import Flask, render_template, redirect, url_for, request, session, flash
from database import get_db_connection, create_table
import subprocess

app = Flask(__name__)
app.secret_key="secret123"
create_table()
process = None

@app.route('/')
def index():
    if 'user' not in session:
        return redirect(url_for('login'))
    return render_template('index.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')

        if not username or not password:
            flash("Form data missing", "error")
            return redirect(url_for('login'))

        conn = get_db_connection()
        user = conn.execute(
            "SELECT * FROM users WHERE username=? AND password=?",
            (username, password)
        ).fetchone()
        conn.close()

        if user:
            session['user'] = username
            return redirect(url_for('index'))
        else:
            flash("Invalid username or password","error")
            return redirect(url_for('login'))
    return render_template('login.html')


@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')

        if not username or not email or not password:
            flash("Form data missing","error")
            return redirect(url_for('register'))

        conn = get_db_connection()

        existing_user = conn.execute(
            "Select * FROM users WHERE username=? OR email=?",
            (username, email)
        ).fetchone()
        if existing_user:
            conn.close()
            flash("Username or Email alredy exists",'error')
            return redirect(url_for('register'))
        conn.execute(
            "INSERT INTO users (username, email, password) VALUES (?, ?, ?)",
            (username, email, password)
        )
        conn.commit()
        conn.close()
        flash("Register successfully! please login","success")
        return redirect(url_for('login'))

    return render_template('register.html')


@app.route('/logout')
def logout():
    session.pop('user', None)
    flash("Logged out successfully","success")
    return redirect(url_for('login'))


@app.route('/start_detection', methods=['POST'])
def start_recognition():
    global process
    if process is None:
        process = subprocess.Popen([r"C:/Users/USER/PycharmProjects/HandSignDetection/.venv/Scripts/python.exe",
                                    r"C:\Users\USER\PycharmProjects\HandSignDetection\test.py"])

    return redirect(url_for('index'))


@app.route('/stop_detection', methods=['POST'])
def stop_recognition():
    global process
    if process is not None:
        process.terminate()
        process.wait()
        process = None
    return redirect(url_for('index'))


if __name__ == '__main__':
    app.run(debug=True)