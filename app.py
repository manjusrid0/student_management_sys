from flask import Flask, render_template, redirect, url_for, request, flash
from flask_sqlalchemy import SQLAlchemy
import os

app = Flask(__name__)
app.secret_key = "supersecretkey"
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

# ---------------- DATABASE MODELS ---------------- #
class Student(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    roll_no = db.Column(db.String(20), unique=True, nullable=False)
    name = db.Column(db.String(50), nullable=False)
    email = db.Column(db.String(50), unique=True, nullable=False)
    password = db.Column(db.String(50), nullable=False)
    attendance = db.Column(db.Integer, default=0)  # %
    subject1 = db.Column(db.Integer, default=0)
    subject2 = db.Column(db.Integer, default=0)
    subject3 = db.Column(db.Integer, default=0)
    subject4 = db.Column(db.Integer, default=0)
    subject5 = db.Column(db.Integer, default=0)
    subject6 = db.Column(db.Integer, default=0)

    @property
    def total_marks(self):
        return self.subject1 + self.subject2 + self.subject3 + self.subject4 + self.subject5 + self.subject6

    @property
    def percentage(self):
        return round(self.total_marks / 6, 2)


class Admin(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password = db.Column(db.String(50), nullable=False)


# ---------------- CREATE DATABASE ----------------- #
with app.app_context():
    db.create_all()
    # Create default admin if not exists
    if not Admin.query.filter_by(username="admin").first():
        admin = Admin(username="admin", password="admin123")
        db.session.add(admin)
        db.session.commit()


# ---------------- ROUTES ---------------- #

@app.route("/", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        role = request.form.get("role")
        username = request.form.get("username")
        password = request.form.get("password")
        if role == "admin":
            admin = Admin.query.filter_by(username=username, password=password).first()
            if admin:
                return redirect(url_for("admin_dashboard"))
        else:
            student = Student.query.filter_by(roll_no=username, password=password).first()
            if student:
                return redirect(url_for("student_dashboard", roll_no=student.roll_no))
        flash("Invalid credentials", "danger")
    return render_template("login.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name")
        email = request.form.get("email")
        roll_no = request.form.get("roll_no")
        password = request.form.get("password")
        if Student.query.filter_by(roll_no=roll_no).first():
            flash("Roll number already exists", "danger")
            return redirect(url_for("register"))
        student = Student(name=name, email=email, roll_no=roll_no, password=password)
        db.session.add(student)
        db.session.commit()
        flash("Registration successful", "success")
        return redirect(url_for("login"))
    return render_template("register.html")


@app.route("/admin", methods=["GET", "POST"])
def admin_dashboard():
    students = Student.query.all()
    if request.method == "POST":
        roll_no = request.form.get("roll_no")
        student = Student.query.filter_by(roll_no=roll_no).first()
        if student:
            student.attendance = int(request.form.get("attendance"))
            student.subject1 = int(request.form.get("subject1"))
            student.subject2 = int(request.form.get("subject2"))
            student.subject3 = int(request.form.get("subject3"))
            student.subject4 = int(request.form.get("subject4"))
            student.subject5 = int(request.form.get("subject5"))
            student.subject6 = int(request.form.get("subject6"))
            db.session.commit()
            flash("Student attendance & marks updated", "success")
        else:
            flash("Student not found", "danger")
    return render_template("admin_dashboard.html", students=students)

@app.route("/student/<roll_no>")
def student_dashboard(roll_no):
    student = Student.query.filter_by(roll_no=roll_no).first()
    if not student:
        flash("Student not found", "danger")
        return redirect(url_for("login"))
    subjects = [student.subject1, student.subject2, student.subject3,
                student.subject4, student.subject5, student.subject6]
    return render_template("student_dashboard.html", student=student, subjects=subjects)

if __name__ == "__main__":
    # Ensure database folder exists
    #os.makedirs(os.path.dirname("database.db"), exist_ok=True)
    app.run(debug=True)