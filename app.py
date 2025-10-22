import os
from datetime import datetime
from flask import Flask, render_template, redirect, url_for, flash, request, abort
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from config import config
from models import db, User, System, AccessRequest, AuditLog
from forms import (LoginForm, RegistrationForm, AccessRequestForm, ApprovalForm,
                   SystemForm, UserManagementForm)

# Initialize Flask app
app = Flask(__name__)
env = os.environ.get('FLASK_ENV', 'development')
app.config.from_object(config[env])

# Initialize extensions
db.init_app(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'
login_manager.login_message = 'Please log in to access this page.'


@login_manager.user_loader
def load_user(user_id):
    """Load user for Flask-Login"""
    return User.query.get(int(user_id))


def log_action(action, details=None, access_request_id=None):
    """Create audit log entry"""
    log = AuditLog(
        user_id=current_user.id,
        access_request_id=access_request_id,
        action=action,
        details=details,
        ip_address=request.remote_addr
    )
    db.session.add(log)
    db.session.commit()


# ==================== Authentication Routes ====================

@app.route('/login', methods=['GET', 'POST'])
def login():
    """User login page"""
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))

    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(username=form.username.data).first()
        if user and user.check_password(form.password.data):
            if not user.is_active:
                flash('Your account has been deactivated. Please contact administrator.', 'danger')
                return redirect(url_for('login'))

            login_user(user, remember=form.remember_me.data)
            log_action('user_login', f'User {user.username} logged in')
            flash(f'Welcome back, {user.full_name}!', 'success')

            next_page = request.args.get('next')
            return redirect(next_page) if next_page else redirect(url_for('dashboard'))
        else:
            flash('Invalid username or password.', 'danger')

    return render_template('login.html', form=form)


@app.route('/register', methods=['GET', 'POST'])
def register():
    """User registration page"""
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))

    form = RegistrationForm()
    if form.validate_on_submit():
        user = User(
            username=form.username.data,
            email=form.email.data,
            full_name=form.full_name.data,
            department=form.department.data,
            role='requester'  # Default role
        )
        user.set_password(form.password.data)
        db.session.add(user)
        db.session.commit()

        flash('Registration successful! Please log in.', 'success')
        return redirect(url_for('login'))

    return render_template('register.html', form=form)


@app.route('/logout')
@login_required
def logout():
    """User logout"""
    log_action('user_logout', f'User {current_user.username} logged out')
    logout_user()
    flash('You have been logged out successfully.', 'info')
    return redirect(url_for('login'))


# ==================== Dashboard Routes ====================

@app.route('/')
@app.route('/dashboard')
@login_required
def dashboard():
    """Main dashboard"""
    # Get statistics
    if current_user.is_approver():
        pending_count = AccessRequest.query.filter_by(status='pending').count()
        total_requests = AccessRequest.query.count()
        approved_count = AccessRequest.query.filter_by(status='approved').count()
        recent_requests = AccessRequest.query.order_by(AccessRequest.created_at.desc()).limit(10).all()
    else:
        pending_count = AccessRequest.query.filter_by(requester_id=current_user.id, status='pending').count()
        total_requests = AccessRequest.query.filter_by(requester_id=current_user.id).count()
        approved_count = AccessRequest.query.filter_by(requester_id=current_user.id, status='approved').count()
        recent_requests = AccessRequest.query.filter_by(requester_id=current_user.id).order_by(
            AccessRequest.created_at.desc()).limit(10).all()

    stats = {
        'total': total_requests,
        'pending': pending_count,
        'approved': approved_count,
        'rejected': AccessRequest.query.filter_by(status='rejected').count()
    }

    return render_template('dashboard.html', stats=stats, recent_requests=recent_requests)


# ==================== Access Request Routes ====================

@app.route('/requests')
@login_required
def list_requests():
    """List all access requests"""
    page = request.args.get('page', 1, type=int)
    status_filter = request.args.get('status', 'all')

    if current_user.is_approver():
        query = AccessRequest.query
    else:
        query = AccessRequest.query.filter_by(requester_id=current_user.id)

    if status_filter != 'all':
        query = query.filter_by(status=status_filter)

    requests = query.order_by(AccessRequest.created_at.desc()).paginate(
        page=page, per_page=20, error_out=False
    )

    return render_template('requests/list.html', requests=requests, status_filter=status_filter)


@app.route('/requests/new', methods=['GET', 'POST'])
@login_required
def new_request():
    """Create new access request"""
    form = AccessRequestForm()

    # Populate system choices
    systems = System.query.filter_by(is_active=True).all()
    form.system_id.choices = [(s.id, s.name) for s in systems]

    if form.validate_on_submit():
        access_request = AccessRequest(
            requester_id=current_user.id,
            system_id=form.system_id.data,
            access_level=form.access_level.data,
            justification=form.justification.data,
            employee_name=form.employee_name.data,
            employee_email=form.employee_email.data,
            employee_department=form.employee_department.data,
            start_date=form.start_date.data,
            manager_name=form.manager_name.data,
            priority=form.priority.data,
            status='pending'
        )
        db.session.add(access_request)
        db.session.commit()

        log_action('request_created', f'Created access request #{access_request.id}', access_request.id)
        flash('Access request submitted successfully!', 'success')
        return redirect(url_for('view_request', request_id=access_request.id))

    return render_template('requests/new.html', form=form)


@app.route('/requests/<int:request_id>')
@login_required
def view_request(request_id):
    """View request details"""
    access_request = AccessRequest.query.get_or_404(request_id)

    # Check permissions
    if not current_user.is_approver() and access_request.requester_id != current_user.id:
        abort(403)

    audit_trail = access_request.audit_logs.order_by(AuditLog.timestamp.desc()).all()
    return render_template('requests/view.html', request=access_request, audit_trail=audit_trail)


@app.route('/requests/<int:request_id>/approve', methods=['GET', 'POST'])
@login_required
def approve_request(request_id):
    """Approve or reject access request"""
    if not current_user.is_approver():
        abort(403)

    access_request = AccessRequest.query.get_or_404(request_id)

    if access_request.status != 'pending':
        flash('This request has already been processed.', 'warning')
        return redirect(url_for('view_request', request_id=request_id))

    form = ApprovalForm()
    if form.validate_on_submit():
        action = form.action.data
        access_request.status = 'approved' if action == 'approve' else 'rejected'
        access_request.approver_id = current_user.id
        access_request.approval_date = datetime.utcnow()
        access_request.approval_notes = form.notes.data

        db.session.commit()

        log_action(
            f'request_{action}d',
            f'Request #{request_id} {action}d by {current_user.username}',
            request_id
        )

        flash(f'Request {action}d successfully!', 'success')
        return redirect(url_for('view_request', request_id=request_id))

    return render_template('requests/approve.html', request=access_request, form=form)


# ==================== Admin Routes ====================

@app.route('/admin')
@login_required
def admin_dashboard():
    """Admin dashboard"""
    if not current_user.is_admin():
        abort(403)

    users_count = User.query.count()
    systems_count = System.query.count()
    total_requests = AccessRequest.query.count()
    recent_activity = AuditLog.query.order_by(AuditLog.timestamp.desc()).limit(20).all()

    stats = {
        'users': users_count,
        'systems': systems_count,
        'requests': total_requests
    }

    return render_template('admin/dashboard.html', stats=stats, recent_activity=recent_activity)


@app.route('/admin/users')
@login_required
def admin_users():
    """Manage users"""
    if not current_user.is_admin():
        abort(403)

    users = User.query.order_by(User.created_at.desc()).all()
    return render_template('admin/users.html', users=users)


@app.route('/admin/users/<int:user_id>/edit', methods=['GET', 'POST'])
@login_required
def edit_user(user_id):
    """Edit user"""
    if not current_user.is_admin():
        abort(403)

    user = User.query.get_or_404(user_id)
    form = UserManagementForm(obj=user)

    if form.validate_on_submit():
        user.username = form.username.data
        user.email = form.email.data
        user.full_name = form.full_name.data
        user.department = form.department.data
        user.role = form.role.data
        user.is_active = form.is_active.data

        db.session.commit()
        log_action('user_updated', f'Updated user {user.username}')
        flash('User updated successfully!', 'success')
        return redirect(url_for('admin_users'))

    return render_template('admin/edit_user.html', form=form, user=user)


@app.route('/admin/systems')
@login_required
def admin_systems():
    """Manage systems"""
    if not current_user.is_admin():
        abort(403)

    systems = System.query.order_by(System.name).all()
    return render_template('admin/systems.html', systems=systems)


@app.route('/admin/systems/new', methods=['GET', 'POST'])
@login_required
def new_system():
    """Add new system"""
    if not current_user.is_admin():
        abort(403)

    form = SystemForm()
    if form.validate_on_submit():
        system = System(
            name=form.name.data,
            description=form.description.data,
            category=form.category.data,
            requires_approval=form.requires_approval.data,
            is_active=form.is_active.data
        )
        db.session.add(system)
        db.session.commit()

        log_action('system_created', f'Created system {system.name}')
        flash('System added successfully!', 'success')
        return redirect(url_for('admin_systems'))

    return render_template('admin/edit_system.html', form=form, system=None)


@app.route('/admin/systems/<int:system_id>/edit', methods=['GET', 'POST'])
@login_required
def edit_system(system_id):
    """Edit system"""
    if not current_user.is_admin():
        abort(403)

    system = System.query.get_or_404(system_id)
    form = SystemForm(obj=system)

    if form.validate_on_submit():
        system.name = form.name.data
        system.description = form.description.data
        system.category = form.category.data
        system.requires_approval = form.requires_approval.data
        system.is_active = form.is_active.data

        db.session.commit()
        log_action('system_updated', f'Updated system {system.name}')
        flash('System updated successfully!', 'success')
        return redirect(url_for('admin_systems'))

    return render_template('admin/edit_system.html', form=form, system=system)


# ==================== Error Handlers ====================

@app.errorhandler(403)
def forbidden(error):
    """Handle 403 Forbidden errors"""
    return render_template('errors/403.html'), 403


@app.errorhandler(404)
def not_found(error):
    """Handle 404 Not Found errors"""
    return render_template('errors/404.html'), 404


@app.errorhandler(500)
def internal_error(error):
    """Handle 500 Internal Server errors"""
    db.session.rollback()
    return render_template('errors/500.html'), 500


# ==================== Template Filters ====================

@app.template_filter('datetime')
def format_datetime(value):
    """Format datetime for display"""
    if value is None:
        return ''
    return value.strftime('%Y-%m-%d %H:%M')


@app.template_filter('date')
def format_date(value):
    """Format date for display"""
    if value is None:
        return ''
    return value.strftime('%Y-%m-%d')


# ==================== CLI Commands ====================

@app.cli.command()
def init_db():
    """Initialize the database"""
    db.create_all()
    print('Database initialized successfully!')


@app.cli.command()
def seed_db():
    """Seed database with sample data"""
    # Create admin user
    admin = User(
        username='admin',
        email='admin@example.com',
        full_name='System Administrator',
        department='IT',
        role='admin'
    )
    admin.set_password('admin123')
    db.session.add(admin)

    # Create approver user
    approver = User(
        username='approver',
        email='approver@example.com',
        full_name='John Approver',
        department='IT',
        role='approver'
    )
    approver.set_password('approver123')
    db.session.add(approver)

    # Create regular user
    user = User(
        username='user',
        email='user@example.com',
        full_name='Jane User',
        department='Engineering',
        role='requester'
    )
    user.set_password('user123')
    db.session.add(user)

    # Create sample systems
    systems_data = [
        {'name': 'GitHub', 'description': 'Source code repository and collaboration platform',
         'category': 'development'},
        {'name': 'AWS Console', 'description': 'Amazon Web Services cloud platform',
         'category': 'cloud'},
        {'name': 'Slack', 'description': 'Team communication and collaboration',
         'category': 'communication'},
        {'name': 'Jira', 'description': 'Project management and issue tracking',
         'category': 'development'},
        {'name': 'Confluence', 'description': 'Team documentation and knowledge base',
         'category': 'communication'},
        {'name': 'VPN Access', 'description': 'Corporate VPN for remote access',
         'category': 'security'},
    ]

    for sys_data in systems_data:
        system = System(**sys_data)
        db.session.add(system)

    db.session.commit()
    print('Database seeded successfully!')
    print('\nDefault users created:')
    print('  Admin    - username: admin    password: admin123')
    print('  Approver - username: approver password: approver123')
    print('  User     - username: user     password: user123')


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
