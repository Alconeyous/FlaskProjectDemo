#!/usr/bin/env python3
"""
Database management script for Flask Professional
Run this script to perform database operations
Supports both SQLite (development) and MySQL (production)
"""

import os
from dotenv import load_dotenv
from main import app, db, Employee

# Load environment variables
load_dotenv()

def get_database_type():
    """Get the current database type from the URI"""
    database_url = os.environ.get('DATABASE_URL', 'mysql+pymysql://root:@localhost/employee_info')
    if database_url.startswith('mysql'):
        return 'mysql'
    elif database_url.startswith('sqlite'):
        return 'sqlite'
    else:
        return 'unknown'

def create_tables():
    """Create all database tables"""
    db_type = get_database_type()
    print(f"📋 Using {db_type.upper()} database")

    with app.app_context():
        try:
            db.create_all()
            print("✅ Database tables created successfully!")
        except Exception as e:
            print(f"❌ Failed to create tables: {e}")
            print("💡 Make sure your database is running and credentials are correct")

def drop_tables():
    """Drop all database tables"""
    db_type = get_database_type()
    print(f"📋 Using {db_type.upper()} database")

    with app.app_context():
        try:
            db.drop_all()
            print("✅ Database tables dropped successfully!")
        except Exception as e:
            print(f"❌ Failed to drop tables: {e}")

def add_sample_users():
    """Add some sample employees to the database"""
    db_type = get_database_type()
    print(f"📋 Using {db_type.upper()} database")

    with app.app_context():
        # Check if employees already exist
        try:
            if Employee.query.count() > 0:
                print("❌ Sample employees already exist!")
                return
        except Exception as e:
            print(f"❌ Database connection error: {e}")
            return

        sample_employees = [
            Employee(name='John Doe', email='john@example.com', phone='123-456-7890', department='Engineering', position='Software Engineer', salary=75000.00),
            Employee(name='Jane Smith', email='jane@example.com', phone='098-765-4321', department='HR', position='HR Manager', salary=65000.00),
            Employee(name='Admin User', email='admin@employeeinfo.com', phone='555-123-4567', department='IT', position='System Administrator', salary=80000.00)
        ]

        try:
            for employee in sample_employees:
                db.session.add(employee)

            db.session.commit()
            print("✅ Sample employees added successfully!")
        except Exception as e:
            db.session.rollback()
            print(f"❌ Failed to add sample employees: {e}")

def list_users():
    """List all employees in the database"""
    db_type = get_database_type()
    print(f"📋 Using {db_type.upper()} database")

    with app.app_context():
        try:
            employees = Employee.query.all()
            if not employees:
                print("❌ No employees found in database!")
                return

            print("📋 Registered Employees:")
            print("-" * 70)
            for employee in employees:
                print(f"ID: {employee.id}")
                print(f"Name: {employee.name}")
                print(f"Email: {employee.email}")
                print(f"Phone: {employee.phone or 'N/A'}")
                print(f"Department: {employee.department or 'N/A'}")
                print(f"Position: {employee.position or 'N/A'}")
                print(f"Salary: ${employee.salary:.2f}" if employee.salary else "Salary: N/A")
                print(f"Created: {employee.created_at.strftime('%Y-%m-%d %H:%M') if employee.created_at else 'N/A'}")
                print("-" * 70)
                print("-" * 50)
        except Exception as e:
            print(f"❌ Failed to list users: {e}")

def find_user_by_email(email):
    """Find an employee by email"""
    db_type = get_database_type()
    print(f"📋 Using {db_type.upper()} database")

    with app.app_context():
        try:
            employee = Employee.query.filter_by(email=email).first()
            if employee:
                print(f"✅ Found employee: {employee.name} ({employee.email})")
                print(f"   Phone: {employee.phone or 'N/A'}")
                print(f"   Department: {employee.department or 'N/A'}")
                print(f"   Position: {employee.position or 'N/A'}")
                print(f"   Salary: ${employee.salary:.2f}" if employee.salary else "   Salary: N/A")
                print(f"   Created: {employee.created_at.strftime('%Y-%m-%d %H:%M') if employee.created_at else 'N/A'}")
            else:
                print(f"❌ No employee found with email: {email}")
        except Exception as e:
            print(f"❌ Failed to find employee: {e}")

def show_database_info():
    """Show current database configuration"""
    db_type = get_database_type()
    database_url = os.environ.get('DATABASE_URL', 'mysql+pymysql://root:@localhost/employee_info')

    print("📋 Database Configuration:")
    print(f"   Type: {db_type.upper()}")
    print(f"   URL: {database_url}")
    print(f"   Environment: {os.environ.get('FLASK_ENV', 'production')}")

    with app.app_context():
        try:
            employee_count = Employee.query.count()
            print(f"   Employees in database: {employee_count}")
        except Exception as e:
            print(f"   Status: ❌ Connection failed - {e}")

if __name__ == '__main__':
    import sys

    if len(sys.argv) < 2:
        print("Usage: python db_manager.py <command>")
        print("Commands:")
        print("  create    - Create database tables")
        print("  drop      - Drop database tables")
        print("  sample    - Add sample employees")
        print("  list      - List all employees")
        print("  find <email> - Find employee by email")
        print("  info      - Show database information")
        sys.exit(1)

    command = sys.argv[1]

    if command == 'create':
        create_tables()
    elif command == 'drop':
        drop_tables()
    elif command == 'sample':
        add_sample_users()
    elif command == 'list':
        list_users()
    elif command == 'find' and len(sys.argv) > 2:
        find_user_by_email(sys.argv[2])
    elif command == 'info':
        show_database_info()
    else:
        print("❌ Invalid command!")
        sys.exit(1)