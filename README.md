# Employee Info - MySQL Setup Guide

This guide will help you set up the Employee Info application with MySQL database.

## 🚀 Quick Setup

### 1. Install MySQL

**Windows:**
- Download from: https://dev.mysql.com/downloads/mysql/
- Run installer, set root password to empty
- Install MySQL Workbench for database management

**Linux (Ubuntu/Debian):**
```bash
sudo apt update
sudo apt install mysql-server
sudo systemctl start mysql
sudo systemctl enable mysql
sudo mysql -e "ALTER USER 'root'@'localhost' IDENTIFIED WITH mysql_native_password BY '';"
```

### 2. Configure Environment

Copy the example environment file:
```bash
cp .env.example .env
```

Update `.env` with your database credentials:
```env
DATABASE_URL=mysql+pymysql://root:@localhost/employee_info
SECRET_KEY=your-super-secret-key-change-this-in-production
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Setup MySQL Database

Run the setup script:
```bash
python setup_mysql.py
```

This will:
- Check MySQL installation
- Verify service is running
- Test database connection
- Create the `flask_demo` database

### 5. Migrate Data from SQLite

Migrate your existing data:
```bash
python migrate_db.py both
```

This will:
- Create MySQL database (if needed)
- Migrate all employees from SQLite to MySQL

### 6. Test the Setup

```bash
# Check database info
python db_manager.py info

# List employees
python db_manager.py list

# Run the application
python main.py
```

## 📋 Database Management Commands

```bash
# Database information
python db_manager.py info

# Create tables
python db_manager.py create

# Add sample employees
python db_manager.py sample

# List all employees
python db_manager.py list

# Find employee by email
python db_manager.py find employee@example.com

# Drop all tables (⚠️ destructive)
python db_manager.py drop
```

## 🔧 Troubleshooting

### Connection Issues
- Make sure MySQL service is running
- Check credentials in `.env` file
- Verify database exists: `python setup_mysql.py`

### Migration Issues
- Ensure SQLite database exists (`instance/users.db`)
- Check MySQL connection: `python setup_mysql.py`

### Permission Issues
- Make sure MySQL root user has database creation privileges
- Try running commands as root user

## 📁 Project Structure

```
flask-demo/
├── main.py                 # Flask application
├── db_manager.py          # Database management
├── migrate_db.py          # Migration scripts
├── setup_mysql.py         # MySQL setup
├── requirements.txt       # Python dependencies
├── .env.example          # Environment template
├── instance/             # Database files
│   └── users.db          # SQLite (development)
├── templates/            # Jinja2 templates
└── static/               # CSS, JS, images
```

## 🔒 Security Notes

- Change the default MySQL root password in production
- Use strong SECRET_KEY in `.env`
- Never commit `.env` file to version control
- Consider using connection pooling for high traffic

## 🚀 Production Deployment

For production, consider:
- Using managed MySQL (AWS RDS, Google Cloud SQL, etc.)
- Setting up database migrations with Flask-Migrate
- Implementing password hashing with werkzeug
- Adding SSL/TLS encryption
- Setting up database backups

---

Happy coding! 🎉