#!/usr/bin/env python3
"""
MySQL Setup Script for Flask Demo
This script helps you set up MySQL for your Flask application
"""

import os
import subprocess
import sys

# Add XAMPP MySQL bin path to environment
if sys.platform == "win32":
    os.environ["PATH"] += os.pathsep + r"D:\xampp\mysql\bin"

def check_mysql_installed():
    """Check if MySQL is installed"""
    try:
        result = subprocess.run(['mysql', '--version'], capture_output=True, text=True)
        if result.returncode == 0:
            print(f"✅ MySQL is installed: {result.stdout.strip()}")
            return True
        else:
            print("❌ MySQL is not installed or not in PATH")
            return False
    except FileNotFoundError:
        print("❌ MySQL is not installed or not in PATH")
        return False

def check_mysql_service():
    """Check if MySQL service is running"""
    try:
        if sys.platform == "win32":
            # Check for XAMPP mysqld process
            task_result = subprocess.run(['tasklist', '/FI', 'IMAGENAME eq mysqld.exe'], capture_output=True, text=True)
            if 'mysqld.exe' in task_result.stdout:
                print("✅ MySQL (XAMPP) process is running")
                return True
            
            # Fallback to standard service check
            result = subprocess.run(['sc', 'query', 'mysql'], capture_output=True, text=True)
            if 'RUNNING' in result.stdout:
                print("✅ MySQL service is running")
                return True
            else:
                print("❌ MySQL service is not running")
                return False
        else:
            result = subprocess.run(['systemctl', 'is-active', 'mysql'], capture_output=True, text=True)
            if result.returncode == 0:
                print("✅ MySQL service is running")
                return True
            else:
                print("❌ MySQL service is not running")
                return False
    except Exception as e:
        print(f"❌ Could not check MySQL service status: {e}")
        return False

def test_database_connection():
    """Test connection to MySQL database"""
    try:
        import pymysql
        conn = pymysql.connect(
            host="localhost",
            port=3306,
            user="root",
            password="",
            database="mysql"  # Connect to default mysql database first
        )
        conn.close()
        print("✅ Successfully connected to MySQL!")
        return True
    except ImportError:
        print("❌ PyMySQL not installed. Run: pip install PyMySQL")
        return False
    except Exception as e:
        print(f"❌ Could not connect to MySQL: {e}")
        print("💡 Make sure MySQL is running and root password is empty")
        return False

def create_database():
    """Create the employee_info database"""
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
        print("✅ Database 'employee_info' created successfully!")

        cursor.close()
        conn.close()
        return True

    except Exception as e:
        print(f"❌ Failed to create database: {e}")
        return False

def main():
    """Main setup function"""
    print("🚀 Flask MySQL Setup")
    print("=" * 40)

    # Check MySQL installation
    if not check_mysql_installed():
        print("\n📋 MySQL Installation Instructions:")
        print("Windows:")
        print("1. Download MySQL from: https://dev.mysql.com/downloads/mysql/")
        print("2. Run the installer")
        print("3. Set root password to empty when prompted")
        print("4. Make sure to install MySQL Workbench")
        print("\nLinux (Ubuntu/Debian):")
        print("sudo apt update")
        print("sudo apt install mysql-server")
        print("sudo systemctl start mysql")
        print("sudo systemctl enable mysql")
        print("sudo mysql -e \"ALTER USER 'root'@'localhost' IDENTIFIED WITH mysql_native_password BY '';\"")
        return

    # Check if service is running
    if not check_mysql_service():
        print("\n📋 To start MySQL service:")
        if sys.platform == "win32":
            print("If using XAMPP: Open XAMPP Control Panel and click 'Start' next to MySQL.")
            print("Otherwise:")
            print("1. Open Services (services.msc)")
            print("2. Find 'mysql' service")
            print("3. Right-click and select 'Start'")
        else:
            print("sudo systemctl start mysql")
        return

    # Test connection
    if not test_database_connection():
        print("\n📋 MySQL Connection Issues:")
        print("1. Make sure MySQL is running")
        print("2. Check that root password is empty")
        print("3. Try connecting with MySQL Workbench to verify credentials")
        return

    # Create database
    if create_database():
        print("\n🎉 MySQL setup completed successfully!")
        print("\n📋 Next steps:")
        print("1. Copy .env.example to .env and update DATABASE_URL if needed")
        print("2. Run: python migrate_db.py both")
        print("3. Run: python main.py")
    else:
        print("\n❌ Database creation failed")

if __name__ == '__main__':
    main()