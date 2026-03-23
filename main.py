from flask import Flask, render_template, request, flash, redirect, url_for, session
from flask_sqlalchemy import SQLAlchemy
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'your-secret-key-here')  # Required for flash messages and sessions

# Database configuration
# MySQL connection string
# Format: mysql+pymysql://username:password@host:port/database_name
app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL', 'mysql+pymysql://root:@localhost/employee_info')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False  # Disable modification tracking for performance



# Initialize SQLAlchemy
db = SQLAlchemy(app)

# Employee model
class Employee(db.Model):
    __tablename__ = 'add_employee'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(80), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    phone = db.Column(db.String(20))
    department = db.Column(db.String(50))
    position = db.Column(db.String(50))
    salary = db.Column(db.Float)
    created_at = db.Column(db.DateTime, default=db.func.current_timestamp())

    def __repr__(self):
        return f'<Employee {self.name}>'

# Create database tables
try:
    with app.app_context():
        db.create_all()
except Exception as e:
    # If DB server isn't running during app startup, print warning and continue.
    # This allows the app to start and show useful error messages during connection tests.
    print(f"⚠️ Could not initialize database: {e}")

# Example route to view all employees (for demonstration - remove in production!)
@app.route('/employees')
def employees():
    if 'user_id' not in session:
        flash('Please login to view employees.', 'error')
        return redirect(url_for('registration'))

    all_employees = Employee.query.all()
    return render_template('employees.html', employees=all_employees)

# Example route to get employee by ID
@app.route('/employee/<int:employee_id>')
def get_employee(employee_id):
    employee = Employee.query.get_or_404(employee_id)
    return f'Employee: {employee.name}, Email: {employee.email}, Phone: {employee.phone}, Department: {employee.department}, Position: {employee.position}, Salary: {employee.salary}'

@app.route('/')
def home():
    return render_template('home.html')

@app.route('/aboutus')
@app.route('/about')
@app.route('/about-us')
def aboutus():
    return render_template('aboutus.html')

@app.route('/contact', methods=['GET', 'POST'])
def contactus():
    if request.method == 'POST':
        # Handle POST request - process form data
        name = request.form.get('name')
        email = request.form.get('email')
        message = request.form.get('message')

        # Basic validation
        if not name or not email or not message:
            flash('All fields are required!', 'error')
            return redirect(url_for('contactus'))

        # Here you would typically save to database or send email
        # For now, just show success message
        flash(f'Thank you {name}! Your message has been sent successfully.', 'success')
        return redirect(url_for('contactus'))

    # Handle GET request - display the form
    return render_template('contactus.html')

@app.route('/registration', methods=['GET', 'POST'])
def registration():
    if request.method == 'POST':
        # Handle POST request - process registration data
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')
        confirm_password = request.form.get('confirm_password')
        phone = request.form.get('phone')
        agree = request.form.get('agree')

        # Basic validation
        if not username or not email or not password or not confirm_password:
            flash('Username, email, and password are required!', 'error')
            return redirect(url_for('registration'))

        if password != confirm_password:
            flash('Passwords do not match!', 'error')
            return redirect(url_for('registration'))

        if len(password) < 6:
            flash('Password must be at least 6 characters long!', 'error')
            return redirect(url_for('registration'))

        if not agree:
            flash('You must agree to the Terms and Conditions!', 'error')
            return redirect(url_for('registration'))

        # Check if user already exists
        existing_user = User.query.filter_by(email=email).first()
        if existing_user:
            flash('Email already registered!', 'error')
            return redirect(url_for('registration'))

        existing_username = User.query.filter_by(username=username).first()
        if existing_username:
            flash('Username already taken!', 'error')
            return redirect(url_for('registration'))

        # Create new user
        new_user = User(
            username=username,
            email=email,
            password=password,  # In production, hash this password!
            phone=phone if phone else None
        )

        try:
            db.session.add(new_user)
            db.session.commit()

            # Store user data in session for success page
            session['username'] = username
            session['email'] = email
            session['phone'] = phone if phone else 'Not provided'
            session['user_id'] = new_user.id

            flash('Registration successful!', 'success')
            return redirect(url_for('registration_success'))

        except Exception as e:
            db.session.rollback()
            flash('Registration failed. Please try again.', 'error')
            return redirect(url_for('registration'))

    # Handle GET request - display the form
    return render_template('registration.html')

@app.route('/add_employee', methods=['POST'])
def add_employee():
    # Handle POST request - process employee data
    name = request.form.get('name')
    email = request.form.get('email')
    phone = request.form.get('phone')
    department = request.form.get('department')
    position = request.form.get('position')
    salary = request.form.get('salary')

    # Basic validation
    if not name or not email:
        flash('Name and email are required!', 'error')
        return redirect(url_for('add_employee_form'))

    try:
        salary = float(salary) if salary else None
    except ValueError:
        flash('Invalid salary format!', 'error')
        return redirect(url_for('add_employee_form'))

    # Check if employee already exists
    existing_employee = Employee.query.filter_by(email=email).first()
    if existing_employee:
        flash('Email already registered!', 'error')
        return redirect(url_for('add_employee_form'))

    # Create new employee
    new_employee = Employee(
        name=name,
        email=email,
        phone=phone if phone else None,
        department=department if department else None,
        position=position if position else None,
        salary=salary
    )

    try:
        db.session.add(new_employee)
        db.session.commit()

        # Save summary for confirmation page
        session['employee_name'] = new_employee.name
        session['employee_email'] = new_employee.email
        session['employee_department'] = new_employee.department
        session['employee_position'] = new_employee.position

        flash('Employee added successfully!', 'success')
        return redirect(url_for('employee_success'))
    except Exception as e:
        db.session.rollback()
        flash('Failed to add employee. Please try again.', 'error')
        return redirect(url_for('add_employee_form'))

@app.route('/employee_success')
def employee_success():
    if 'employee_name' not in session:
        return redirect(url_for('add_employee_form'))
    return render_template('employee_success.html')

@app.route('/add_employee', methods=['GET'])
def add_employee_form():
    return render_template('add_employee.html')

@app.route('/data-transfer')
def data_transfer():
    """Educational page about different data transfer methods"""
    return render_template('data_transfer.html')







if __name__ == '__main__':
    app.run(debug=True)
