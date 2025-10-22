- 👋 Hi, I'm @Chzow
- 👀 I'm interested in cybersecurity and learning how to code.
- 🌱 I'm currently learning Python and working on tryhackme.

---

# Systems Access Management Application

A comprehensive web application for managing systems access requests and employee onboarding. Built with Flask, SQLite, and Bootstrap.

## Features

- **User Authentication & Authorization**: Secure login with role-based access control (Admin, Approver, Requester)
- **Access Request Management**: Submit, track, and manage access requests for various systems
- **Approval Workflow**: Multi-stage approval process with detailed audit trails
- **Dashboard & Analytics**: Real-time statistics and insights into access requests
- **Admin Panel**: Manage users, systems, and view system-wide activity
- **Audit Logging**: Complete audit trail of all actions for compliance and security
- **Responsive UI**: Modern Bootstrap 5 interface that works on all devices

## Technology Stack

- **Backend**: Python 3.x, Flask 3.0
- **Database**: SQLite (easily upgradable to PostgreSQL/MySQL)
- **Frontend**: Bootstrap 5, Bootstrap Icons
- **Authentication**: Flask-Login with password hashing
- **Forms**: Flask-WTF with CSRF protection

## Quick Start

### Prerequisites

- Python 3.8 or higher
- pip (Python package manager)
- virtualenv (recommended)

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/Chzow/Chzow.git
   cd Chzow
   ```

2. **Create and activate a virtual environment**
   ```bash
   # On Linux/Mac
   python3 -m venv venv
   source venv/bin/activate

   # On Windows
   python -m venv venv
   venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**
   ```bash
   # Copy the example environment file
   cp .env.example .env

   # Edit .env and set your SECRET_KEY (use a random string in production)
   ```

5. **Initialize the database**
   ```bash
   flask init-db
   ```

6. **Seed with sample data (optional)**
   ```bash
   flask seed-db
   ```

7. **Run the application**
   ```bash
   python run.py
   ```

8. **Access the application**
   - Open your browser and navigate to: `http://localhost:5000`
   - Use one of the demo accounts (if you seeded the database):
     - **Admin**: `admin` / `admin123`
     - **Approver**: `approver` / `approver123`
     - **User**: `user` / `user123`

## User Roles

### Requester
- Submit access requests for new employees
- View their own request history
- Track request status

### Approver
- All Requester permissions
- View and approve/reject access requests
- Add approval notes

### Admin
- All Approver permissions
- Manage users (create, edit, deactivate)
- Manage systems (add, edit, configure)
- View system-wide audit logs
- Access admin dashboard

## Application Structure

```
Chzow/
├── app.py                  # Main Flask application
├── models.py               # Database models
├── forms.py                # WTForms for user input
├── config.py               # Application configuration
├── run.py                  # Application runner script
├── requirements.txt        # Python dependencies
├── .env.example           # Example environment variables
├── templates/             # HTML templates
│   ├── base.html          # Base template with navigation
│   ├── dashboard.html     # Main dashboard
│   ├── login.html         # Login page
│   ├── register.html      # Registration page
│   ├── requests/          # Request management templates
│   │   ├── list.html
│   │   ├── new.html
│   │   ├── view.html
│   │   └── approve.html
│   ├── admin/             # Admin panel templates
│   │   ├── dashboard.html
│   │   ├── users.html
│   │   ├── edit_user.html
│   │   ├── systems.html
│   │   └── edit_system.html
│   └── errors/            # Error pages
│       ├── 403.html
│       ├── 404.html
│       └── 500.html
└── static/                # Static files (CSS, JS, images)
```

## Database Models

### User
- Authentication and authorization
- Stores user credentials, role, and profile information

### System
- Represents systems/applications that can be requested
- Configurable approval requirements and access levels

### AccessRequest
- Main entity for access requests
- Tracks employee information, system access, and approval status

### AuditLog
- Complete audit trail of all system actions
- Tracks user actions, timestamps, and IP addresses

## Configuration

### Environment Variables

Create a `.env` file in the root directory:

```env
SECRET_KEY=your-secret-key-here
DATABASE_URI=sqlite:///access_management.db
FLASK_ENV=development
FLASK_DEBUG=True
```

### Production Deployment

For production deployment:

1. Change `FLASK_ENV` to `production`
2. Set a strong `SECRET_KEY`
3. Use PostgreSQL or MySQL instead of SQLite
4. Enable HTTPS and set `SESSION_COOKIE_SECURE=True`
5. Configure proper logging
6. Use a production WSGI server (Gunicorn, uWSGI)

## API Endpoints

| Endpoint | Method | Description | Auth Required |
|----------|--------|-------------|---------------|
| `/login` | GET, POST | User login | No |
| `/register` | GET, POST | User registration | No |
| `/logout` | GET | User logout | Yes |
| `/dashboard` | GET | Main dashboard | Yes |
| `/requests` | GET | List all requests | Yes |
| `/requests/new` | GET, POST | Create new request | Yes |
| `/requests/<id>` | GET | View request details | Yes |
| `/requests/<id>/approve` | GET, POST | Approve/reject request | Approver |
| `/admin` | GET | Admin dashboard | Admin |
| `/admin/users` | GET | Manage users | Admin |
| `/admin/systems` | GET | Manage systems | Admin |

## Security Features

- Password hashing with Werkzeug
- CSRF protection on all forms
- Session management with secure cookies
- Role-based access control (RBAC)
- SQL injection protection via SQLAlchemy ORM
- XSS protection via Jinja2 auto-escaping
- Audit logging for compliance

## Development

### Running Tests

```bash
# Run tests (to be implemented)
pytest
```

### Database Migrations

```bash
# Initialize database
flask init-db

# Seed with sample data
flask seed-db
```

### Adding New Systems

1. Log in as an admin
2. Navigate to Admin → Manage Systems
3. Click "Add System"
4. Fill in system details and save

## Troubleshooting

### Port Already in Use
If port 5000 is already in use, modify the port in `run.py`:
```python
app.run(host='0.0.0.0', port=8000, debug=True)
```

### Database Errors
Reset the database:
```bash
rm access_management.db
flask init-db
flask seed-db
```

### Import Errors
Ensure all dependencies are installed:
```bash
pip install -r requirements.txt
```

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## License

This project is open source and available for educational purposes.

## Support

For questions or issues, please open an issue on GitHub.

---

<!---
Chzow/Chzow is a ✨ special ✨ repository because its `README.md` (this file) appears on your GitHub profile.
You can click the Preview link to take a look at your changes.
--->
