#!/usr/bin/env python3
"""
Database migration script: SQLite to MySQL
Run this script to migrate your data from SQLite to MySQL
"""

import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from main import User, db

def migrate_sqlite_to_mysql():
    """Migrate data from SQLite to MySQL"""

    # SQLite connection (source)
    sqlite_engine = create_engine('sqlite:///instance/users.db')
    SQLiteSession = sessionmaker(bind=sqlite_engine)
    sqlite_session = SQLiteSession()

    # MySQL connection (target) - using the same config as main.py
    mysql_url = os.environ.get('DATABASE_URL', 'mysql+pymysql://root:@localhost/employee_info')
    mysql_engine = create_engine(mysql_url)
    MySQLSession = sessionmaker(bind=mysql_engine)
    mysql_session = MySQLSession()

    try:
        # Create tables in MySQL
        print("📋 Creating tables in MySQL...")
        User.__table__.create(mysql_engine, checkfirst=True)

        # Get all users from SQLite
        sqlite_users = sqlite_session.query(User).all()
        print(f"📋 Found {len(sqlite_users)} users in SQLite database")

        # Migrate each user
        migrated_count = 0
        for user in sqlite_users:
            # Check if user already exists in MySQL
            existing_user = mysql_session.query(User).filter_by(email=user.email).first()
            if existing_user:
                print(f"⚠️  User {user.email} already exists in MySQL, skipping...")
                continue

            # Create new user in MySQL
            new_user = User(
                username=user.username,
                email=user.email,
                password=user.password,
                phone=user.phone,
                created_at=user.created_at
            )
            mysql_session.add(new_user)
            migrated_count += 1

        # Commit the transaction
        mysql_session.commit()
        print(f"✅ Successfully migrated {migrated_count} users to MySQL!")

    except Exception as e:
        print(f"❌ Migration failed: {e}")
        mysql_session.rollback()
        return False

    finally:
        sqlite_session.close()
        mysql_session.close()

    return True

def setup_mysql_database():
    """Create the MySQL database if it doesn't exist"""
    try:
        import pymysql
        # Connect to MySQL without specifying database
        conn = pymysql.connect(
            host="localhost",
            port=3306,
            user="root",
            password=""
        )
        cursor = conn.cursor()

        # Create database if it doesn't exist
        cursor.execute("CREATE DATABASE IF NOT EXISTS employee_info")
        print("✅ MySQL database 'employee_info' created successfully!")

        cursor.close()
        conn.close()
        return True

    except Exception as e:
        print(f"❌ Failed to create MySQL database: {e}")
        return False

if __name__ == '__main__':
    import sys

    if len(sys.argv) < 2:
        print("Usage: python migrate_db.py <command>")
        print("Commands:")
        print("  setup    - Create MySQL database")
        print("  migrate  - Migrate data from SQLite to MySQL")
        print("  both     - Setup database and migrate data")
        sys.exit(1)

    command = sys.argv[1]

    if command == 'setup':
        success = setup_mysql_database()
    elif command == 'migrate':
        success = migrate_sqlite_to_mysql()
    elif command == 'both':
        print("📋 Setting up MySQL database...")
        if setup_mysql_database():
            print("📋 Migrating data...")
            success = migrate_sqlite_to_mysql()
        else:
            success = False
    else:
        print("❌ Invalid command!")
        sys.exit(1)

    if success:
        print("🎉 Operation completed successfully!")
    else:
        print("❌ Operation failed!")
        sys.exit(1)