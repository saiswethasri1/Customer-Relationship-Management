import os
from flask import Blueprint, render_template, redirect, url_for, flash, request, current_app, Response
from flask_login import login_user, logout_user, login_required, current_user
from app.models import db, User, Customer, Lead, Deal, Ticket, Activity, Notification
from datetime import datetime
from functools import wraps
from werkzeug.utils import secure_filename

main = Blueprint('main', __name__)

def role_required(role):
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if not current_user.is_authenticated or current_user.role != role:
                flash('You do not have permission to access this page.', 'danger')
                return redirect(url_for('main.dashboard'))
            return f(*args, **kwargs)
        return decorated_function
    return decorator

def log_activity(type, description, customer_id=None, user_id=None):
    # Only log if we have a user_id (either passed or from authenticated user)
    if user_id is None:
        if not current_user.is_authenticated:
            return  # Don't log if user is anonymous
        user_id = current_user.id
    
    try:
        activity = Activity(
            user_id=user_id,
            customer_id=customer_id,
            type=type,
            description=description,
            completed=True
        )
        db.session.add(activity)
        db.session.commit()
    except Exception as e:
        print(f"Error logging activity: {e}")
        db.session.rollback()

def log_notification(user_id, message):
    """Create a notification for a user."""
    try:
        note = Notification(user_id=user_id, message=message)
        db.session.add(note)
        db.session.commit()
    except Exception as e:
        print(f"Error logging notification: {e}")
        db.session.rollback()

@main.route('/')
def index():
    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard'))
    return redirect(url_for('main.login'))

@main.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        user = User.query.filter_by(email=email).first()
        if user and user.check_password(password):
            login_user(user)
            return redirect(url_for('main.dashboard'))
        flash('Invalid email or password', 'danger')
    return render_template('login.html')

@main.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('main.login'))

@main.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard'))
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        password = request.form.get('password')
        
        if User.query.filter_by(email=email).first():
            flash('Email already registered', 'danger')
            return redirect(url_for('main.register'))
            
        user = User(name=name, email=email, role='Sales')
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        
        log_activity('User', f'User registered: {name}', user_id=user.id)
        log_notification(user.id, 'Welcome to the CRM!')
        flash('Account created! Please log in.', 'success')
        return redirect(url_for('main.login'))
    return render_template('register.html')

@main.route('/users')
@login_required
@role_required('Admin')
def users():
    all_users = User.query.all()
    return render_template('users.html', users=all_users)

@main.route('/user/add', methods=['GET', 'POST'])
@login_required
@role_required('Admin')
def add_user():
    if request.method == 'POST':
        user = User(
            name=request.form.get('name'),
            email=request.form.get('email'),
            role=request.form.get('role')
        )
        user.set_password(request.form.get('password'))
        db.session.add(user)
        db.session.commit()
        log_activity('User', f'Created new user: {user.name} ({user.role})')
        flash('User created successfully!', 'success')
        return redirect(url_for('main.users'))
    return render_template('user_form.html')

@main.route('/user/delete/<int:id>', methods=['POST'])
@login_required
@role_required('Admin')
def delete_user(id):
    if id == current_user.id:
        flash('You cannot delete your own account!', 'danger')
        return redirect(url_for('main.users'))
    user = User.query.get_or_404(id)
    name = user.name
    db.session.delete(user)
    db.session.commit()
    log_activity('User', f'Deleted user: {name}')
    flash('User deleted successfully!', 'success')
    return redirect(url_for('main.users'))

@main.route('/dashboard')
@login_required
def dashboard():
    stats = {
        'total_customers': Customer.query.count(),
        'total_leads': Lead.query.count(),
        'active_deals': Deal.query.filter(Deal.stage != 'Closed Won', Deal.stage != 'Closed Lost').count(),
        'open_tickets': Ticket.query.filter(Ticket.status != 'Closed').count(),
        'revenue': db.session.query(db.func.sum(Deal.value)).filter(Deal.stage == 'Closed Won').scalar() or 0
    }
    
    # Dynamic Chart Data (Last 6 Months)
    chart_labels = []
    chart_data = []
    import datetime
    for i in range(5, -1, -1):
        target_date = datetime.datetime.now() - datetime.timedelta(days=i*30)
        month_label = target_date.strftime('%b')
        month_pattern = target_date.strftime('%Y-%m')
        
        chart_labels.append(month_label)
        rev = db.session.query(db.func.sum(Deal.value)).filter(
            Deal.stage == 'Closed Won',
            db.func.strftime('%Y-%m', Deal.created_at) == month_pattern
        ).scalar() or 0
        chart_data.append(float(rev))

    recent_activities = Activity.query.order_by(Activity.created_at.desc()).limit(5).all()
    recent_tickets = Ticket.query.order_by(Ticket.created_at.desc()).limit(3).all()
    return render_template('dashboard.html', 
                          stats=stats, 
                          activities=recent_activities, 
                          tickets=recent_tickets,
                          chart_labels=chart_labels,
                          chart_data=chart_data)

@main.route('/customers')
@login_required
def customers():
    search = request.args.get('search')
    if search:
        all_customers = Customer.query.filter(
            (Customer.name.like(f'%{search}%')) | 
            (Customer.email.like(f'%{search}%')) | 
            (Customer.company.like(f'%{search}%'))
        ).all()
    else:
        all_customers = Customer.query.all()
    return render_template('customers.html', customers=all_customers)

@main.route('/customer/<int:id>')
@login_required
def customer_detail(id):
    customer = Customer.query.get_or_404(id)
    activities = Activity.query.filter_by(customer_id=id).order_by(Activity.created_at.desc()).all()
    return render_template('customer_detail.html', customer=customer, activities=activities)

@main.route('/customer/<int:id>/note', methods=['POST'])
@login_required
def add_note(id):
    customer = Customer.query.get_or_404(id)
    description = request.form.get('description')
    if description:
        log_activity('Note', description, customer.id)
        flash('Note added successfully!', 'success')
    return redirect(url_for('main.customer_detail', id=id))

@main.route('/customer/add', methods=['GET', 'POST'])
@login_required
def add_customer():
    if request.method == 'POST':
        customer = Customer(
            name=request.form.get('name'),
            email=request.form.get('email'),
            phone=request.form.get('phone'),
            company=request.form.get('company'),
            address=request.form.get('address'),
            city=request.form.get('city'),
            status=request.form.get('status', 'Active')
        )
        db.session.add(customer)
        db.session.commit()
        log_activity('Customer', f'Added new customer: {customer.name}', customer.id)
        flash('Customer added successfully!', 'success')
        return redirect(url_for('main.customers'))
    return render_template('customer_form.html')

@main.route('/customer/edit/<int:id>', methods=['GET', 'POST'])
@login_required
def edit_customer(id):
    customer = Customer.query.get_or_404(id)
    if request.method == 'POST':
        customer.name = request.form.get('name')
        customer.email = request.form.get('email')
        customer.phone = request.form.get('phone')
        customer.company = request.form.get('company')
        customer.address = request.form.get('address')
        customer.city = request.form.get('city')
        customer.status = request.form.get('status', 'Active')
        db.session.commit()
        log_activity('Customer', f'Updated customer: {customer.name}', customer.id)
        flash('Customer updated successfully!', 'success')
        return redirect(url_for('main.customers'))
    return render_template('customer_form.html', customer=customer)

@main.route('/customer/delete/<int:id>', methods=['POST'])
@login_required
@role_required('Admin')
def delete_customer(id):
    customer = Customer.query.get_or_404(id)
    name = customer.name
    db.session.delete(customer)
    db.session.commit()
    log_activity('Customer', f'Deleted customer: {name}')
    flash('Customer deleted successfully!', 'success')
    return redirect(url_for('main.customers'))

@main.route('/leads')
@login_required
def leads():
    all_leads = Lead.query.all()
    return render_template('leads.html', leads=all_leads)

@main.route('/lead/add', methods=['GET', 'POST'])
@login_required
def add_lead():
    if request.method == 'POST':
        lead = Lead(
            customer_id=request.form.get('customer_id'),
            source=request.form.get('source'),
            status='New',
            assigned_to=current_user.id
        )
        db.session.add(lead)
        db.session.commit()
        log_activity('Lead', f'New lead created for {lead.customer.name}', lead.customer_id)
        flash('Lead created successfully!', 'success')
        return redirect(url_for('main.leads'))
    customers = Customer.query.all()
    return render_template('lead_form.html', customers=customers)

@main.route('/lead/edit/<int:id>', methods=['GET', 'POST'])
@login_required
def edit_lead(id):
    lead = Lead.query.get_or_404(id)
    if request.method == 'POST':
        lead.customer_id = request.form.get('customer_id')
        lead.source = request.form.get('source')
        lead.status = request.form.get('status')
        db.session.commit()
        log_activity('Lead', f'Updated lead for {lead.customer.name}', lead.customer_id)
        flash('Lead updated successfully!', 'success')
        return redirect(url_for('main.leads'))
    customers = Customer.query.all()
    return render_template('lead_form.html', lead=lead, customers=customers)

@main.route('/lead/delete/<int:id>', methods=['POST'])
@login_required
def delete_lead(id):
    lead = Lead.query.get_or_404(id)
    customer_id = lead.customer_id
    customer_name = lead.customer.name
    db.session.delete(lead)
    db.session.commit()
    log_activity('Lead', f'Deleted lead for {customer_name}', customer_id)
    flash('Lead deleted successfully!', 'success')
    return redirect(url_for('main.leads'))

@main.route('/deals')
@login_required
def deals():
    all_deals = Deal.query.all()
    return render_template('deals.html', deals=all_deals)

@main.route('/deal/add', methods=['GET', 'POST'])
@login_required
def add_deal():
    if request.method == 'POST':
        deal = Deal(
            lead_id=request.form.get('lead_id'),
            value=float(request.form.get('value')),
            stage='Prospect',
            close_date=datetime.strptime(request.form.get('close_date'), '%Y-%m-%d').date()
        )
        db.session.add(deal)
        db.session.commit()
        log_activity('Deal', f'Closed Won deal: ${deal.value:,.2f}' if deal.stage == 'Closed Won' else f'New deal created: ${deal.value:,.2f}', deal.lead.customer_id)
        flash('Deal created successfully!', 'success')
        return redirect(url_for('main.deals'))
    leads = Lead.query.all()
    return render_template('deal_form.html', leads=leads)

@main.route('/deal/edit/<int:id>', methods=['GET', 'POST'])
@login_required
def edit_deal(id):
    deal = Deal.query.get_or_404(id)
    if request.method == 'POST':
        old_stage = deal.stage
        deal.lead_id = request.form.get('lead_id')
        deal.value = float(request.form.get('value'))
        deal.stage = request.form.get('stage')
        deal.close_date = datetime.strptime(request.form.get('close_date'), '%Y-%m-%d').date()
        
        # Automatically send message to client and set closed date when deal is marked as Closed Won
        if deal.stage == 'Closed Won' and old_stage != 'Closed Won':
            # Set the close date to today if not already set
            if not deal.close_date or deal.close_date > datetime.now().date():
                deal.close_date = datetime.now().date()
            
            # Create an activity log for the automatic message sent
            customer = deal.lead.customer
            email_activity = Activity(
                user_id=current_user.id,
                customer_id=customer.id,
                type='Email',
                description=f'Automated message sent to {customer.name} ({customer.email}) confirming deal acceptance of ${deal.value:,.2f}',
                email_status='Sent',
                sent_at=datetime.utcnow(),
                completed=True
            )
            db.session.add(email_activity)
            
            # Create a notification for the user
            log_notification(current_user.id, f'Automatic message sent to {customer.name} for deal worth ${deal.value:,.2f}')
        
        db.session.commit()
        log_activity('Deal', f'Updated deal for {deal.lead.customer.name}: ${deal.value:,.2f}', deal.lead.customer_id)
        flash('Deal updated successfully!', 'success')
        return redirect(url_for('main.deals'))
    leads = Lead.query.all()
    return render_template('deal_form.html', deal=deal, leads=leads)

@main.route('/deal/delete/<int:id>', methods=['POST'])
@login_required
def delete_deal(id):
    deal = Deal.query.get_or_404(id)
    customer_id = deal.lead.customer_id
    customer_name = deal.lead.customer.name
    value = deal.value
    db.session.delete(deal)
    db.session.commit()
    log_activity('Deal', f'Deleted deal for {customer_name}: ${value:,.2f}', customer_id)
    flash('Deal deleted successfully!', 'success')
    return redirect(url_for('main.deals'))

@main.route('/deal/mark-closed/<int:id>', methods=['POST'])
@login_required
def mark_deal_closed(id):
    deal = Deal.query.get_or_404(id)
    old_stage = deal.stage
    
    if old_stage != 'Closed Won':
        deal.stage = 'Closed Won'
        deal.close_date = datetime.now().date()
        
        # Create an activity log for the automatic message sent
        customer = deal.lead.customer
        email_activity = Activity(
            user_id=current_user.id,
            customer_id=customer.id,
            type='Email',
            description=f'Automated message sent to {customer.name} ({customer.email}) confirming deal acceptance of ${deal.value:,.2f}',
            email_status='Sent',
            sent_at=datetime.utcnow(),
            completed=True
        )
        db.session.add(email_activity)
        
        # Create a notification for the user
        log_notification(current_user.id, f'Automatic message sent to {customer.name} for deal worth ${deal.value:,.2f}')
        
        db.session.commit()
        log_activity('Deal', f'Marked deal as closed won for {customer.name}: ${deal.value:,.2f}', customer.id)
        flash(f'Deal marked as Closed Won! Automatic message sent to {customer.name}.', 'success')
    else:
        flash('Deal is already marked as Closed Won!', 'info')
    
    return redirect(url_for('main.deals'))

@main.route('/tickets')
@login_required
def tickets():
    all_tickets = Ticket.query.all()
    return render_template('tickets.html', tickets=all_tickets)

@main.route('/ticket/add', methods=['GET', 'POST'])
@login_required
def add_ticket():
    if request.method == 'POST':
        ticket = Ticket(
            customer_id=request.form.get('customer_id'),
            subject=request.form.get('subject'),
            description=request.form.get('description'),
            status='Open',
            assigned_to=current_user.id
        )
        db.session.add(ticket)
        db.session.commit()
        log_activity('Ticket', f'Opened new ticket: {ticket.subject}', ticket.customer_id)
        flash('Ticket submitted successfully!', 'success')
        return redirect(url_for('main.tickets'))
    customers = Customer.query.all()
    return render_template('ticket_form.html', customers=customers)

@main.route('/ticket/edit/<int:id>', methods=['GET', 'POST'])
@login_required
def edit_ticket(id):
    ticket = Ticket.query.get_or_404(id)
    if request.method == 'POST':
        ticket.customer_id = request.form.get('customer_id')
        ticket.subject = request.form.get('subject')
        ticket.description = request.form.get('description')
        ticket.status = request.form.get('status')
        db.session.commit()
        log_activity('Ticket', f'Updated ticket: {ticket.subject} ({ticket.status})', ticket.customer_id)
        flash('Ticket updated successfully!', 'success')
        return redirect(url_for('main.tickets'))
    customers = Customer.query.all()
    return render_template('ticket_form.html', ticket=ticket, customers=customers)

@main.route('/ticket/delete/<int:id>', methods=['POST'])
@login_required
def delete_ticket(id):
    ticket = Ticket.query.get_or_404(id)
    db.session.delete(ticket)
    db.session.commit()
    flash('Ticket deleted successfully!', 'success')
    return redirect(url_for('main.tickets'))

@main.route('/reports')
@login_required
@role_required('Admin')
def reports():
    # Monthly Sales Data
    monthly_sales = db.session.query(
        db.func.strftime('%Y-%m', Deal.created_at).label('month'),
        db.func.sum(Deal.value).label('total')
    ).filter(Deal.stage == 'Closed Won').group_by('month').all()

    # Lead Conversion Stats
    total_leads = Lead.query.count()
    converted_leads = Lead.query.filter_by(status='Converted').count()
    conversion_rate = (converted_leads / total_leads * 100) if total_leads > 0 else 0

    # User Performance
    user_stats = db.session.query(
        User.name,
        db.func.count(Deal.id).label('deal_count'),
        db.func.sum(Deal.value).label('total_value')
    ).join(Lead, Lead.assigned_to == User.id).join(Deal, Deal.lead_id == Lead.id).filter(Deal.stage == 'Closed Won').group_by(User.id).all()

    return render_template('reports.html', 
                          monthly_sales=monthly_sales, 
                          conversion_rate=conversion_rate,
                          user_stats=user_stats)

@main.route('/invoice/<int:deal_id>')
@login_required
def invoice(deal_id):
    deal = Deal.query.get_or_404(deal_id)
    return render_template('invoice.html', deal=deal)

@main.route('/customers/export')
@login_required
def export_customers():
    import pandas as pd
    import io
    
    customers = Customer.query.all()
    data = [{
        'Name': c.name,
        'Email': c.email,
        'Phone': c.phone,
        'Company': c.company,
        'City': c.city,
        'Status': c.status
    } for c in customers]
    
    df = pd.DataFrame(data)
    output = io.BytesIO()
    with pd.ExcelWriter(output, engine='xlsxwriter') as writer:
        df.to_excel(writer, index=False, sheet_name='Customers')
    
    output.seek(0)
    return Response(
        output.getvalue(),
        mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-disposition": "attachment; filename=customers_export.xlsx"}
    )

@main.route('/upload', methods=['POST'])
@login_required
def upload_file():
    if 'file' not in request.files:
        flash('No file part', 'danger')
        return redirect(request.referrer)
    
    file = request.files['file']
    customer_id = request.form.get('customer_id')
    
    if file.filename == '':
        flash('No selected file', 'danger')
        return redirect(request.referrer)
        
    if file and customer_id:
        from app.models import CustomerFile
        filename = secure_filename(file.filename)
        # Add timestamp to filename to avoid collisions
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S_')
        unique_filename = timestamp + filename
        
        file_path = os.path.join(current_app.config['UPLOAD_FOLDER'], unique_filename)
        file.save(file_path)
        
        # Calculate size
        size_bytes = os.path.getsize(file_path)
        size_str = f"{size_bytes / 1024:.1f} KB" if size_bytes < 1024*1024 else f"{size_bytes / (1024*1024):.1f} MB"
        
        new_file = CustomerFile(
            customer_id=customer_id,
            filename=unique_filename,
            original_name=file.filename,
            size=size_str
        )
        db.session.add(new_file)
        db.session.commit()
        
        log_activity('File', f'Uploaded document: {file.filename}', customer_id)
        flash(f'File {file.filename} uploaded successfully!', 'success')
        return redirect(request.referrer)
    
    flash('Missing file or customer identification', 'danger')
    return redirect(request.referrer)

@main.route('/download/<int:file_id>')
@login_required
def download_file(file_id):
    from app.models import CustomerFile
    from flask import send_from_directory
    cust_file = CustomerFile.query.get_or_404(file_id)
    return send_from_directory(current_app.config['UPLOAD_FOLDER'], cust_file.filename, as_attachment=True, download_name=cust_file.original_name)
