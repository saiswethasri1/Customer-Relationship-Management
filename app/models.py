from datetime import datetime
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from app import db
import json

class User(db.Model, UserMixin):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
    role = db.Column(db.String(20), default='Sales') # Admin, Sales, Support
    reward_points = db.Column(db.Integer, default=0)
    badges = db.Column(db.Text, default='[]') # JSON string of badges
    total_sales = db.Column(db.Float, default=0.0)
    converted_leads = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.now)

    def set_password(self, password):
        self.password = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password, password)
    
    def add_badge(self, badge):
        badges_list = json.loads(self.badges)
        if badge not in badges_list:
            badges_list.append(badge)
            self.badges = json.dumps(badges_list)

class Customer(db.Model):
    __tablename__ = 'customers'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    phone = db.Column(db.String(20))
    company = db.Column(db.String(100))
    address = db.Column(db.Text)
    city = db.Column(db.String(50))
    status = db.Column(db.String(20), default='Active') # Active, Inactive
    retention_score = db.Column(db.Float, default=0.0)
    last_purchase_date = db.Column(db.DateTime)
    total_orders = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.now)
    
    leads = db.relationship('Lead', backref='customer', lazy=True, cascade="all, delete-orphan")
    tickets = db.relationship('Ticket', backref='customer', lazy=True, cascade="all, delete-orphan")

class Lead(db.Model):
    __tablename__ = 'leads'
    id = db.Column(db.Integer, primary_key=True)
    customer_id = db.Column(db.Integer, db.ForeignKey('customers.id'), nullable=False)
    assigned_to = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    status = db.Column(db.String(20), default='New') # New, Contacted, Interested, Not Interested, Converted
    source = db.Column(db.String(100))
    latitude = db.Column(db.Float)
    longitude = db.Column(db.Float)
    address = db.Column(db.String(255))
    created_at = db.Column(db.DateTime, default=datetime.now)
    
    deals = db.relationship('Deal', backref='lead', lazy=True, cascade="all, delete-orphan")

class Deal(db.Model):
    __tablename__ = 'deals'
    id = db.Column(db.Integer, primary_key=True)
    lead_id = db.Column(db.Integer, db.ForeignKey('leads.id'), nullable=False)
    value = db.Column(db.Float, nullable=False)
    stage = db.Column(db.String(50), default='Prospect') # Prospect, Proposal Sent, Negotiation, Closed Won, Closed Lost
    close_date = db.Column(db.Date)
    created_at = db.Column(db.DateTime, default=datetime.now)

class Ticket(db.Model):
    __tablename__ = 'tickets'
    id = db.Column(db.Integer, primary_key=True)
    customer_id = db.Column(db.Integer, db.ForeignKey('customers.id'), nullable=False)
    subject = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    status = db.Column(db.String(20), default='Open') # Open, In Progress, Resolved, Closed
    assigned_to = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.now)
    resolved_at = db.Column(db.DateTime)
    support_duration = db.Column(db.Float) # in hours

class Activity(db.Model):
    __tablename__ = 'activities'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    customer_id = db.Column(db.Integer, db.ForeignKey('customers.id'), nullable=True)
    type = db.Column(db.String(50)) # Call, Meeting, Note, Email
    description = db.Column(db.Text)
    scheduled_at = db.Column(db.DateTime)
    completed = db.Column(db.Boolean, default=False)
    email_status = db.Column(db.String(20)) # Sent, Failed
    sent_at = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, default=datetime.now)

class Notification(db.Model):
    __tablename__ = 'notifications'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    message = db.Column(db.String(255), nullable=False)
    is_read = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.now)

    user = db.relationship('User', backref=db.backref('notifications', lazy=True, cascade="all, delete-orphan"))

class CustomerFile(db.Model):
    __tablename__ = 'customer_files'
    id = db.Column(db.Integer, primary_key=True)
    customer_id = db.Column(db.Integer, db.ForeignKey('customers.id'), nullable=False)
    filename = db.Column(db.String(255), nullable=False)
    original_name = db.Column(db.String(255), nullable=False)
    size = db.Column(db.String(50))
    uploaded_at = db.Column(db.DateTime, default=datetime.now)
    
    customer = db.relationship('Customer', backref=db.backref('files', lazy=True, cascade="all, delete-orphan"))

class Proposal(db.Model):
    __tablename__ = 'proposals'
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    customer_id = db.Column(db.Integer, db.ForeignKey('customers.id'), nullable=False)
    amount = db.Column(db.Float, nullable=False)
    status = db.Column(db.String(20), default='Draft') # Draft, Sent, Accepted, Rejected
    proposal_date = db.Column(db.DateTime, default=datetime.now)
    created_at = db.Column(db.DateTime, default=datetime.now)
    
    customer = db.relationship('Customer', backref=db.backref('proposals', lazy=True, cascade="all, delete-orphan"))

class Message(db.Model):
    __tablename__ = 'messages'
    id = db.Column(db.Integer, primary_key=True)
    sender_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    receiver_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    content = db.Column(db.Text, nullable=False)
    timestamp = db.Column(db.DateTime, default=datetime.now)
    is_read = db.Column(db.Boolean, default=False)

