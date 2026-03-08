from flask import Flask, render_template, request, redirect, url_for, session, jsonify
from flask_sqlalchemy import SQLAlchemy
from functools import wraps
from datetime import datetime
import os
app = Flask(__name__)
app.secret_key = "super_secret_key"
basedir = os.path.abspath(os.path.dirname(__file__))
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(basedir, 'webapp.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

class Manager(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password = db.Column(db.String(50), nullable=False)

class Task(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    client_name = db.Column(db.String(100), nullable=False)
    details = db.Column(db.String(200), nullable=False)
    date_created = db.Column(db.DateTime, default=datetime.utcnow)
    
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'manager_id' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function
    
@app.route('/')
def index():
    return render_template('index.html')
    
@app.route('/about')

def about():
    return render_template('about.html')
    
@app.route('/form', methods=['GET', 'POST'])

def form():
    greeting = None
    if request.method == 'POST':
        name = request.form.get('name')
        if name:
            greeting = f"Привіт, {name}! Вітаємо у сервісі персонального підбору ділового одягу."
    return render_template('form.html', greeting=greeting)

@app.route('/login', methods=['GET', 'POST'])

def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        manager = Manager.query.filter_by(username=username, password=password).first()
        if manager:
            session['manager_id'] = manager.id
            return redirect(url_for('tasks'))
        return render_template('login.html', error="Невірний логін або пароль.")
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])

def register():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        if not Manager.query.filter_by(username=username).first():
            new_manager = Manager(username=username, password=password)
            db.session.add(new_manager)
            db.session.commit()
            return redirect(url_for('login'))
        return render_template('register.html', error="Користувач вже існує.")
    return render_template('register.html')

@app.route('/logout')

def logout():
    session.pop('manager_id', None)
    return redirect(url_for('index'))
    
@app.route('/tasks', methods=['GET', 'POST'])
@login_required

def tasks():
    if request.method == 'POST':
        client_name = request.form.get('client_name')
        details = request.form.get('details')
        if client_name and details:
            new_task = Task(client_name=client_name, details=details)
            db.session.add(new_task)
            db.session.commit()
        return redirect(url_for('tasks'))
    all_tasks = Task.query.order_by(Task.date_created.desc()).all()
    return render_template('tasks.html', tasks=all_tasks)
@app.route('/tasks/delete/<int:id>')
@login_required

def delete_task(id):
    task = Task.query.get_or_404(id)
    db.session.delete(task)
    db.session.commit()
    return redirect(url_for('tasks'))
@app.route('/tasks/edit/<int:id>', methods=['GET', 'POST'])
@login_required

def edit_task(id):
    task = Task.query.get_or_404(id)
    if request.method == 'POST':
        task.client_name = request.form.get('client_name')
        task.details = request.form.get('details')
        db.session.commit()
        return redirect(url_for('tasks'))
    return render_template('edit_task.html', task=task)
@app.route('/api/tasks', methods=['GET'])

def api_get_tasks():
    tasks = Task.query.all()
    return jsonify([{'id': t.id, 'client': t.client_name, 'details': t.details} for t in tasks])
@app.route('/api/tasks', methods=['POST'])

def api_create_task():
    data = request.get_json()
    if not data or not 'client_name' in data or not 'details' in data:
        return jsonify({'error': 'Недостатньо даних'}), 400
    new_task = Task(client_name=data['client_name'], details=data['details'])
    db.session.add(new_task)
    db.session.commit()
    return jsonify({'message': 'Завдання успішно створено', 'id': new_task.id}), 201
@app.route('/api/tasks/<int:id>', methods=['PUT', 'PATCH'])

def api_update_task(id):
    task = Task.query.get_or_404(id)
    data = request.get_json()
    if not data:
        return jsonify({'error': 'Порожні дані'}), 400
    task.client_name = data.get('client_name', task.client_name)
    task.details = data.get('details', task.details)
    db.session.commit()
    return jsonify({'message': 'Завдання оновлено'})
@app.route('/api/tasks/<int:id>', methods=['DELETE'])

def api_delete_task(id):
    task = Task.query.get_or_404(id)
    db.session.delete(task)
    db.session.commit()
    return jsonify({'message': 'Завдання видалено'})
if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True, port=5000)
