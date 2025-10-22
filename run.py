#!/usr/bin/env python3
"""
Systems Access Management Application Runner

This script initializes and runs the Flask application.
"""
import os
from app import app, db
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

if __name__ == '__main__':
    # Create database tables if they don't exist
    with app.app_context():
        db.create_all()
        print("Database tables created successfully!")

    # Run the application
    print("\n" + "="*60)
    print("Systems Access Management Application")
    print("="*60)
    print(f"Running on: http://localhost:5000")
    print(f"Environment: {os.environ.get('FLASK_ENV', 'development')}")
    print("\nDefault accounts (run 'flask seed-db' to create):")
    print("  Admin:    admin / admin123")
    print("  Approver: approver / approver123")
    print("  User:     user / user123")
    print("\nPress CTRL+C to quit")
    print("="*60 + "\n")

    app.run(
        host='0.0.0.0',
        port=5000,
        debug=True
    )
