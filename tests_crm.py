import unittest
from app import create_app, db
from app.models import User, Customer, Lead, Deal, Ticket
from config import Config

class TestConfig(Config):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'
    WTF_CSRF_ENABLED = False

class CRMTestCase(unittest.TestCase):
    def setUp(self):
        self.app = create_app(TestConfig)
        self.client = self.app.test_client()
        self.app_context = self.app.app_context()
        self.app_context.push()
        db.create_all()

        # Create Admin User
        self.admin = User(name='Admin User', email='admin@test.com', role='Admin')
        self.admin.set_password('password123')
        db.session.add(self.admin)
        db.session.commit()

    def tearDown(self):
        db.session.remove()
        db.drop_all()
        self.app_context.pop()

    def login(self, email, password):
        return self.client.post('/login', data=dict(
            email=email,
            password=password
        ), follow_redirects=True)

    def test_login_logout(self):
        """Test login and logout functionality"""
        response = self.login('admin@test.com', 'password123')
        self.assertIn(b'Dashboard', response.data)
        
        response = self.client.get('/logout', follow_redirects=True)
        self.assertIn(b'Sign in', response.data)

    def test_customer_management(self):
        """Test adding and viewing customers"""
        self.login('admin@test.com', 'password123')
        
        # Add Customer
        response = self.client.post('/customer/add', data=dict(
            name='Test Customer',
            email='customer@test.com',
            phone='1234567890',
            company='Test Co',
            address='123 Test St',
            city='Test City',
            status='Active'
        ), follow_redirects=True)
        self.assertIn(b'Customer added successfully', response.data)
        
        # View Customers
        response = self.client.get('/customers')
        self.assertIn(b'Test Customer', response.data)

    def test_lead_management(self):
        """Test lead creation and pipeline"""
        self.login('admin@test.com', 'password123')
        
        # Create Customer first
        cust = Customer(name='Lead Cust', email='lead@test.com')
        db.session.add(cust)
        db.session.commit()
        
        # Add Lead
        response = self.client.post('/lead/add', data=dict(
            customer_id=cust.id,
            source='Website'
        ), follow_redirects=True)
        self.assertIn(b'Lead created successfully', response.data)
        self.assertEqual(Lead.query.count(), 1)

    def test_deal_and_invoice(self):
        """Test deal creation and invoice access"""
        self.login('admin@test.com', 'password123')
        
        # Setup Customer and Lead
        cust = Customer(name='Deal Cust', email='deal@test.com')
        db.session.add(cust)
        db.session.commit()
        lead = Lead(customer_id=cust.id, source='Referral')
        db.session.add(lead)
        db.session.commit()
        
        # Add Deal
        response = self.client.post('/deal/add', data=dict(
            lead_id=lead.id,
            value=5000.00,
            close_date='2026-12-31'
        ), follow_redirects=True)
        self.assertIn(b'Deal created successfully', response.data)
        
        # Check Invoice
        deal = Deal.query.first()
        response = self.client.get(f'/invoice/{deal.id}')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'INVOICE', response.data)

    def test_reports_access(self):
        """Test admin reports access"""
        self.login('admin@test.com', 'password123')
        response = self.client.get('/reports')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Reports & Analytics', response.data)

if __name__ == '__main__':
    unittest.main()
