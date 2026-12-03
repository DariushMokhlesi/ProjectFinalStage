# AI Usage:
# I used Claude to better understand Flask and SQLAlchemy and to write
# some of the code and SQL. I tested every feature myself and fixed/simplified
# the code so I understand all of it.

import os
import sqlite3
from flask import Flask, request, redirect, render_template
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import text

BASE = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE, 'app.db')

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + DB_PATH
app.config['SQLALCHEMY_ENGINE_OPTIONS'] = {'isolation_level': 'SERIALIZABLE'}
db = SQLAlchemy(app)

def init_db():
    if not os.path.exists(DB_PATH):
        with sqlite3.connect(DB_PATH) as conn, open(os.path.join(BASE, 'schema.sql')) as f:
            conn.executescript(f.read())

class Split(db.Model):
    __tablename__ = 'Splits'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String, nullable=False)

class MuscleGroup(db.Model):
    __tablename__ = 'MuscleGroups'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String, nullable=False)

class Exercise(db.Model):
    __tablename__ = 'Exercises'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String, nullable=False)
    split_id = db.Column(db.Integer, db.ForeignKey('Splits.id'))
    muscle_group_id = db.Column(db.Integer, db.ForeignKey('MuscleGroups.id'))
    split = db.relationship('Split')
    muscle_group = db.relationship('MuscleGroup')

class Lift(db.Model):
    __tablename__ = 'Lifts'
    id = db.Column(db.Integer, primary_key=True)
    date = db.Column(db.String, nullable=False)
    exercise_id = db.Column(db.Integer, db.ForeignKey("Exercises.id"))
    weight = db.Column(db.Float)
    reps = db.Column(db.Integer)
    exercise = db.relationship('Exercise')


@app.route('/')
def home():
    lifts = Lift.query.order_by(Lift.date.desc(), Lift.id.desc()).all()
    return render_template('list.html', lifts=lifts)

@app.route('/add', methods=['GET', 'POST'])
def add():
    if request.method == 'POST':
        lift = Lift()
        lift.date = request.form['date']
        lift.exercise_id = int(request.form['exercise_id'])
        lift.weight = float(request.form['weight'])
        lift.reps = int(request.form['reps'])
        db.session.add(lift)
        db.session.commit()
        return redirect('/')
    exercises = Exercise.query.order_by(Exercise.split_id, Exercise.name).all()
    return render_template('form.html', title='Add Lift', lift=None, exercises=exercises)

@app.route('/edit/<int:id>', methods=['GET', 'POST'])
def edit(id):
    lift = db.get_or_404(Lift, id)
    if request.method == 'POST':
        lift.date = request.form['date']
        lift.exercise_id = int(request.form['exercise_id'])
        lift.weight = float(request.form['weight'])
        lift.reps = int(request.form['reps'])
        db.session.commit()
        return redirect('/')
    exercises = Exercise.query.order_by(Exercise.split_id, Exercise.name).all()
    return render_template('form.html', title='Edit Lift', lift=lift, exercises=exercises)
   

@app.route('/delete/<int:id>', methods=['POST'])
def delete(id):
    lift = db.get_or_404(Lift, id)
    db.session.delete(lift)
    db.session.commit()
    return redirect('/')

@app.route('/report')
def report():
    splits = db.session.execute(text('SELECT id, name FROM Splits ORDER BY id')).fetchall()

    split_id = request.args.get('split_id', '')
    start = request.args.get('start') or '0000-01-01'
    end = request.args.get('end') or '9999-12-31'

    rows = []
    stats = None
    if split_id:
        params = {'split_id': int(split_id), 'start': start, 'end': end}

        rows = db.session.execute(text('''
            SELECT l.date, e.name AS exercise, l.weight, l.reps
            FROM Lifts l
            JOIN Exercises e ON l.exercise_id = e.id
            WHERE e.split_id = :split_id AND l.date BETWEEN :start AND :end
            ORDER BY l.date
        '''), params).fetchall()

        stats = db.session.execute(text('''
            SELECT COUNT(*) AS sets, 
                ROUND(AVG(l.weight), 1) AS avg_weight, 
                MAX(l.weight) AS max_weight
            FROM Lifts l
            JOIN Exercises e ON l.exercise_id = e.id
            WHERE e.split_id = :split_id AND l.date BETWEEN :start AND :end
        '''), params).fetchone()
                                      
                                      


    return render_template('report.html', splits=splits, rows=rows, stats=stats)


if __name__ == '__main__':
    init_db()
    app.run()