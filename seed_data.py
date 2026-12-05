from app import create_app, db
from app.models import User, Customer, Lead, Deal, Ticket, Activity, CustomerFile
from datetime import datetime, date, timedelta
import sys

def seed(reset=False):
    app = create_app()
    with app.app_context():
        # Check if database already has users
        existing_users = User.query.first()
        
        if existing_users and not reset:
            print("⚠️  Database already has users. Skipping seed to preserve your data.")
            print("💡 To reset and reseed the database, run: python seed_data.py --reset")
            return
        
        # Reset only if explicitly requested
        if reset:
            print("🗑️  Resetting database...")
            db.drop_all()
            print("✓ Database cleared")
        
        # Create tables
        db.create_all()

        # Create Users
        admin = User(name='Admin Admin', email='admin@crm.com', role='Admin')
        admin.set_password('admin123')
        
        sales = User(name='Sarah Sales', email='sarah@crm.com', role='Sales')
        sales.set_password('sales123')
        
        support = User(name='Steve Support', email='steve@crm.com', role='Support')
        support.set_password('support123')
        
        db.session.add_all([admin, sales, support])
        db.session.commit()

        # Create Customers
        customers = [
            Customer(name='TechCorp Solutions', email='contact@techcorp.com', phone='555-0101', company='TechCorp', city='San Francisco', status='Active'),
            Customer(name='Global Logistics', email='info@globallog.com', phone='555-0202', company='Global Logistics', city='New York', status='Active'),
            Customer(name='Eco Green Energy', email='hello@ecogreen.com', phone='555-0303', company='Eco Green', city='Austin', status='Inactive'),
            Customer(name='Future Systems', email='reach@futuresys.com', phone='555-0404', company='Future Systems', city='Seattle', status='Active')
        ]
        db.session.add_all(customers)
        db.session.commit()

        # Create Leads
        leads = [
            Lead(customer_id=customers[0].id, assigned_to=sales.id, status='Interested', source='Website'),
            Lead(customer_id=customers[1].id, assigned_to=sales.id, status='Contacted', source='LinkedIn'),
            Lead(customer_id=customers[3].id, assigned_to=sales.id, status='New', source='Referral')
        ]
        db.session.add_all(leads)
        db.session.commit()

        # Create Deals
        deals = [
            Deal(lead_id=leads[0].id, value=15000.00, stage='Negotiation', close_date=date.today() + timedelta(days=30)),
            Deal(lead_id=leads[1].id, value=8500.00, stage='Proposal Sent', close_date=date.today() + timedelta(days=15)),
            # Historical Won Deals for Chart
            Deal(lead_id=leads[0].id, value=12000.00, stage='Closed Won', created_at=datetime.utcnow() - timedelta(days=35)),
            Deal(lead_id=leads[1].id, value=9500.00, stage='Closed Won', created_at=datetime.utcnow() - timedelta(days=65)),
            Deal(lead_id=leads[0].id, value=18000.00, stage='Closed Won', created_at=datetime.utcnow() - timedelta(days=5)),
            Deal(lead_id=leads[1].id, value=5000.00, stage='Closed Won', created_at=datetime.utcnow() - timedelta(days=95))
        ]
        db.session.add_all(deals)
        db.session.commit()

        # Create Tickets
        tickets = [
            Ticket(customer_id=customers[0].id, subject='Database Connection Timeout', description='Getting connection errors in the morning.', status='Open', assigned_to=support.id),
            Ticket(customer_id=customers[2].id, subject='Refund Request', description='Customer wants a refund for the last service.', status='Resolved', assigned_to=support.id)
        ]
        db.session.add_all(tickets)
        db.session.commit()

        # Create Activities
        activities = [
            Activity(user_id=sales.id, customer_id=customers[0].id, type='Deal', description='Deal Negotiation started', completed=True),
            Activity(user_id=sales.id, customer_id=customers[1].id, type='Lead', description='New Lead from LinkedIn', completed=True),
            Activity(user_id=support.id, customer_id=customers[0].id, type='Ticket', description='Support Ticket: DB Issue', completed=True)
        ]
        db.session.add_all(activities)
        db.session.commit()

        print("Database seeded successfully! ✓")
        print("✓ Created 3 users (admin@crm.com, sarah@crm.com, steve@crm.com)")
        print("✓ Created 4 sample customers")
        print("✓ Created sample leads, deals, and tickets")

if __name__ == '__main__':
    reset = '--reset' in sys.argv
    seed(reset=reset)
