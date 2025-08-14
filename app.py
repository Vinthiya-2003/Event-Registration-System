from flask import Flask, render_template, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
import validators

app = Flask(__name__)
app.secret_key = "secret123"

# PostgreSQL connection
app.config['SQLALCHEMY_DATABASE_URI'] = "mysql+pymysql://root:2003@localhost/event_db"
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# --- Model ---
class Attendee(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), nullable=False)
    event_name = db.Column(db.String(100), nullable=False)

# --- Home: Show Attendees ---
@app.route('/')
def index():
    attendees = Attendee.query.all()
    return render_template('index.html', attendees=attendees)

# --- Add Attendee ---
@app.route('/add', methods=['GET', 'POST'])
def add_attendee():
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        event_name = request.form['event_name']

        if not validators.email(email):
            flash("Invalid email address!", "danger")
            return redirect(url_for('add_attendee'))

        attendee = Attendee(name=name, email=email, event_name=event_name)
        db.session.add(attendee)
        db.session.commit()
        flash("Attendee registered successfully!", "success")
        return redirect(url_for('index'))

    return render_template('add_attendee.html')

# --- Edit Attendee ---
@app.route('/edit/<int:id>', methods=['GET', 'POST'])
def edit_attendee(id):
    attendee = Attendee.query.get_or_404(id)
    if request.method == 'POST':
        attendee.name = request.form['name']
        attendee.email = request.form['email']
        attendee.event_name = request.form['event_name']

        if not validators.email(attendee.email):
            flash("Invalid email address!", "danger")
            return redirect(url_for('edit_attendee', id=id))

        db.session.commit()
        flash("Attendee updated successfully!", "success")
        return redirect(url_for('index'))

    return render_template('edit_attendee.html', attendee=attendee)

# --- Delete Attendee ---
@app.route('/delete/<int:id>')
def delete_attendee(id):
    attendee = Attendee.query.get_or_404(id)
    db.session.delete(attendee)
    db.session.commit()
    flash("Attendee removed successfully!", "danger")
    return redirect(url_for('index'))

if __name__ == '__main__':
    with app.app_context():
     db.create_all()
    app.run(debug=True)
