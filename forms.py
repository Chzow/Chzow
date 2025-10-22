from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, TextAreaField, SelectField, DateField, BooleanField, SubmitField
from wtforms.validators import DataRequired, Email, Length, EqualTo, ValidationError, Optional
from models import User, System


class LoginForm(FlaskForm):
    """User login form"""
    username = StringField('Username', validators=[DataRequired(), Length(min=3, max=80)])
    password = PasswordField('Password', validators=[DataRequired()])
    remember_me = BooleanField('Remember Me')
    submit = SubmitField('Log In')


class RegistrationForm(FlaskForm):
    """User registration form"""
    username = StringField('Username', validators=[DataRequired(), Length(min=3, max=80)])
    email = StringField('Email', validators=[DataRequired(), Email()])
    full_name = StringField('Full Name', validators=[DataRequired(), Length(max=120)])
    department = StringField('Department', validators=[Optional(), Length(max=100)])
    password = PasswordField('Password', validators=[
        DataRequired(),
        Length(min=8, message='Password must be at least 8 characters long')
    ])
    password_confirm = PasswordField('Confirm Password', validators=[
        DataRequired(),
        EqualTo('password', message='Passwords must match')
    ])
    submit = SubmitField('Register')

    def validate_username(self, username):
        """Check if username already exists"""
        user = User.query.filter_by(username=username.data).first()
        if user:
            raise ValidationError('Username already exists. Please choose a different one.')

    def validate_email(self, email):
        """Check if email already exists"""
        user = User.query.filter_by(email=email.data).first()
        if user:
            raise ValidationError('Email already registered. Please use a different one.')


class AccessRequestForm(FlaskForm):
    """Form for submitting access requests"""
    system_id = SelectField('System/Application', coerce=int, validators=[DataRequired()])
    access_level = SelectField('Access Level', choices=[
        ('read', 'Read Only'),
        ('write', 'Read/Write'),
        ('admin', 'Administrator')
    ], validators=[DataRequired()])
    justification = TextAreaField('Business Justification', validators=[
        DataRequired(),
        Length(min=20, max=500, message='Please provide detailed justification (20-500 characters)')
    ])

    # Employee information (for new hire onboarding)
    employee_name = StringField('Employee Name', validators=[DataRequired(), Length(max=120)])
    employee_email = StringField('Employee Email', validators=[DataRequired(), Email()])
    employee_department = StringField('Department', validators=[DataRequired(), Length(max=100)])
    start_date = DateField('Start Date', validators=[DataRequired()], format='%Y-%m-%d')
    manager_name = StringField('Manager Name', validators=[DataRequired(), Length(max=120)])

    priority = SelectField('Priority', choices=[
        ('low', 'Low'),
        ('normal', 'Normal'),
        ('high', 'High'),
        ('urgent', 'Urgent')
    ], default='normal', validators=[DataRequired()])

    submit = SubmitField('Submit Request')


class ApprovalForm(FlaskForm):
    """Form for approving/rejecting access requests"""
    action = SelectField('Action', choices=[
        ('approve', 'Approve'),
        ('reject', 'Reject')
    ], validators=[DataRequired()])
    notes = TextAreaField('Notes', validators=[Optional(), Length(max=500)])
    submit = SubmitField('Submit Decision')


class SystemForm(FlaskForm):
    """Form for adding/editing systems"""
    name = StringField('System Name', validators=[DataRequired(), Length(max=100)])
    description = TextAreaField('Description', validators=[Optional()])
    category = SelectField('Category', choices=[
        ('cloud', 'Cloud Services'),
        ('development', 'Development Tools'),
        ('communication', 'Communication'),
        ('database', 'Database'),
        ('security', 'Security'),
        ('other', 'Other')
    ], validators=[DataRequired()])
    requires_approval = BooleanField('Requires Approval', default=True)
    is_active = BooleanField('Active', default=True)
    submit = SubmitField('Save System')


class UserManagementForm(FlaskForm):
    """Form for admin user management"""
    username = StringField('Username', validators=[DataRequired(), Length(min=3, max=80)])
    email = StringField('Email', validators=[DataRequired(), Email()])
    full_name = StringField('Full Name', validators=[DataRequired(), Length(max=120)])
    department = StringField('Department', validators=[Optional(), Length(max=100)])
    role = SelectField('Role', choices=[
        ('requester', 'Requester'),
        ('approver', 'Approver'),
        ('admin', 'Administrator')
    ], validators=[DataRequired()])
    is_active = BooleanField('Active', default=True)
    submit = SubmitField('Save User')
