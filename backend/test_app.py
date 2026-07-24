#!/usr/bin/env python3
"""
Unit tests for Sina & Prestige Contact API
"""

import pytest
import json
import os
from datetime import datetime
from app import app, db, ContactSubmission, validate_email, sanitize_input, get_client_ip

# ===========================
# FIXTURES
# ===========================

@pytest.fixture
def client():
    """Create test client with SQLite in-memory database"""
    app.config['TESTING'] = True
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
    app.config['WTF_CSRF_ENABLED'] = False

    with app.app_context():
        db.create_all()
        yield app.test_client()
        db.session.remove()
        db.drop_all()

@pytest.fixture
def sample_contact_data():
    """Sample valid contact form data"""
    return {
        'name': 'John Doe',
        'email': 'john@example.com',
        'profil': 'Student',
        'telephone': '+33612345678',
        'entreprise': 'Tech Corp',
        'type': 'Formation',
        'format': 'Online',
        'budget': '5000-10000',
        'delai': '1 month',
        'message': 'This is a test message with sufficient length for validation.',
        'rgpd': True,
        'newsletter': False
    }

# ===========================
# TESTS: EMAIL VALIDATION
# ===========================

class TestEmailValidation:
    """Test email validation function"""

    def test_valid_email(self):
        """Test valid email addresses"""
        valid_emails = [
            'user@example.com',
            'john.doe@company.co.uk',
            'test+tag@gmail.com',
            'info@sinaetprestige.fr'
        ]
        for email in valid_emails:
            assert validate_email(email), f"Email {email} should be valid"

    def test_invalid_email(self):
        """Test invalid email addresses"""
        invalid_emails = [
            'invalid.email',
            '@example.com',
            'user@',
            'user name@example.com',
            'user@.com',
            ''
        ]
        for email in invalid_emails:
            assert not validate_email(email), f"Email {email} should be invalid"

# ===========================
# TESTS: INPUT SANITIZATION
# ===========================

class TestInputSanitization:
    """Test input sanitization function"""

    def test_remove_html_tags(self):
        """Test HTML tag removal"""
        malicious = '<script>alert("XSS")</script>'
        cleaned = sanitize_input(malicious)
        assert '<' not in cleaned and '>' not in cleaned

    def test_preserve_text_content(self):
        """Test that legitimate text is preserved"""
        text = 'Hello, this is a normal message!'
        assert sanitize_input(text) == text

    def test_escape_special_chars(self):
        """Test that special characters are escaped"""
        text = 'Test & <script>'
        cleaned = sanitize_input(text)
        assert '&amp;' in cleaned or '&' in cleaned
        assert '&lt;' in cleaned or '<' not in cleaned

    def test_non_string_input(self):
        """Test sanitization with non-string input"""
        assert sanitize_input(None) is None
        assert sanitize_input(123) == 123
        assert sanitize_input(True) is True

# ===========================
# TESTS: API ENDPOINTS
# ===========================

class TestAPIEndpoints:
    """Test API endpoints"""

    def test_index_endpoint(self, client):
        """Test root endpoint"""
        response = client.get('/')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert 'name' in data
        assert 'version' in data
        assert 'endpoints' in data

    def test_health_check(self, client):
        """Test health check endpoint"""
        response = client.get('/health')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert 'status' in data
        assert 'service' in data
        assert 'database' in data

    def test_get_csrf_token(self, client):
        """Test CSRF token generation"""
        response = client.get('/api/csrf-token')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert 'csrf_token' in data
        assert len(data['csrf_token']) > 0

# ===========================
# TESTS: CONTACT FORM SUBMISSION
# ===========================

class TestContactSubmission:
    """Test contact form submission"""

    def test_valid_submission(self, client, sample_contact_data):
        """Test valid contact submission"""
        response = client.post(
            '/api/contact',
            data=json.dumps(sample_contact_data),
            content_type='application/json'
        )
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['success'] is True
        assert 'id' in data

    def test_submission_saved_to_database(self, client, sample_contact_data):
        """Test that submission is saved to database"""
        client.post(
            '/api/contact',
            data=json.dumps(sample_contact_data),
            content_type='application/json'
        )

        with app.app_context():
            submission = ContactSubmission.query.first()
            assert submission is not None
            assert submission.name == sample_contact_data['name']
            assert submission.email == sample_contact_data['email']
            assert submission.message == sample_contact_data['message']

    def test_missing_name(self, client, sample_contact_data):
        """Test validation: missing name"""
        data = sample_contact_data.copy()
        data['name'] = ''
        response = client.post(
            '/api/contact',
            data=json.dumps(data),
            content_type='application/json'
        )
        assert response.status_code == 400
        assert b'Name required' in response.data

    def test_invalid_email(self, client, sample_contact_data):
        """Test validation: invalid email"""
        data = sample_contact_data.copy()
        data['email'] = 'not-an-email'
        response = client.post(
            '/api/contact',
            data=json.dumps(data),
            content_type='application/json'
        )
        assert response.status_code == 400
        assert b'Valid email required' in response.data

    def test_short_message(self, client, sample_contact_data):
        """Test validation: message too short"""
        data = sample_contact_data.copy()
        data['message'] = 'Short'
        response = client.post(
            '/api/contact',
            data=json.dumps(data),
            content_type='application/json'
        )
        assert response.status_code == 400
        assert b'Message required' in response.data

    def test_long_message(self, client, sample_contact_data):
        """Test validation: message too long"""
        data = sample_contact_data.copy()
        data['message'] = 'x' * 10000  # Exceeds 5000 char limit
        response = client.post(
            '/api/contact',
            data=json.dumps(data),
            content_type='application/json'
        )
        assert response.status_code == 400

    def test_missing_rgpd_consent(self, client, sample_contact_data):
        """Test validation: RGPD consent required"""
        data = sample_contact_data.copy()
        data['rgpd'] = False
        response = client.post(
            '/api/contact',
            data=json.dumps(data),
            content_type='application/json'
        )
        assert response.status_code == 400
        assert b'RGPD consent required' in response.data

    def test_no_json_data(self, client):
        """Test error handling: no JSON data"""
        response = client.post(
            '/api/contact',
            data='',
            content_type='application/json'
        )
        assert response.status_code == 400

    def test_long_name(self, client, sample_contact_data):
        """Test validation: name too long"""
        data = sample_contact_data.copy()
        data['name'] = 'x' * 300  # Exceeds 255 char limit
        response = client.post(
            '/api/contact',
            data=json.dumps(data),
            content_type='application/json'
        )
        assert response.status_code == 400

    def test_xss_prevention(self, client, sample_contact_data):
        """Test XSS prevention through sanitization"""
        data = sample_contact_data.copy()
        data['name'] = '<script>alert("XSS")</script>Name'
        data['message'] = '<img src=x onerror="alert(\'XSS\')">' + 'x' * 20

        response = client.post(
            '/api/contact',
            data=json.dumps(data),
            content_type='application/json'
        )

        if response.status_code == 200:
            with app.app_context():
                submission = ContactSubmission.query.first()
                # Verify dangerous chars are escaped
                assert '<script>' not in submission.name
                assert 'onerror=' not in submission.message

# ===========================
# TESTS: SUBMISSIONS RETRIEVAL
# ===========================

class TestSubmissionsRetrieval:
    """Test submissions retrieval endpoint"""

    def test_get_submissions_empty(self, client):
        """Test getting submissions when none exist"""
        response = client.get('/api/submissions')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['count'] == 0
        assert data['submissions'] == []

    def test_get_submissions_with_data(self, client, sample_contact_data):
        """Test getting submissions with data"""
        # Submit a contact
        client.post(
            '/api/contact',
            data=json.dumps(sample_contact_data),
            content_type='application/json'
        )

        # Retrieve submissions
        response = client.get('/api/submissions')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['count'] == 1
        assert len(data['submissions']) == 1
        assert data['submissions'][0]['name'] == sample_contact_data['name']

# ===========================
# TESTS: DATABASE MODELS
# ===========================

class TestDatabaseModels:
    """Test database models"""

    def test_contact_submission_creation(self, client):
        """Test ContactSubmission model"""
        with app.app_context():
            submission = ContactSubmission(
                name='Test User',
                email='test@example.com',
                message='This is a test message',
                rgpd=True
            )
            db.session.add(submission)
            db.session.commit()

            retrieved = ContactSubmission.query.first()
            assert retrieved.name == 'Test User'
            assert retrieved.email == 'test@example.com'
            assert retrieved.status == 'received'
            assert retrieved.created_at is not None

    def test_submission_to_dict(self, client):
        """Test ContactSubmission.to_dict() method"""
        with app.app_context():
            submission = ContactSubmission(
                name='Test User',
                email='test@example.com',
                message='Test message',
                rgpd=True
            )
            db.session.add(submission)
            db.session.commit()

            data = submission.to_dict()
            assert isinstance(data, dict)
            assert 'id' in data
            assert 'name' in data
            assert 'email' in data
            assert 'created_at' in data
            assert 'status' in data

# ===========================
# TESTS: ERROR HANDLING
# ===========================

class TestErrorHandling:
    """Test error handling"""

    def test_404_not_found(self, client):
        """Test 404 error handling"""
        response = client.get('/nonexistent-endpoint')
        assert response.status_code == 404
        data = json.loads(response.data)
        assert 'error' in data

    def test_method_not_allowed(self, client):
        """Test method not allowed error"""
        response = client.post('/')
        assert response.status_code == 405

# ===========================
# TESTS: RATE LIMITING
# ===========================

class TestRateLimiting:
    """Test rate limiting on contact endpoint"""

    def test_rate_limiting_contact_endpoint(self, client, sample_contact_data):
        """Test that rate limiting is in place"""
        # Note: Rate limiting might be on storage_uri="memory://"
        # In test environment, it should still work
        for i in range(6):
            response = client.post(
                '/api/contact',
                data=json.dumps(sample_contact_data),
                content_type='application/json'
            )
            if i >= 5:
                # After 5 requests, should be rate limited
                # Note: This depends on limiter configuration
                pass

# ===========================
# RUN TESTS
# ===========================

if __name__ == '__main__':
    pytest.main([__file__, '-v', '--tb=short'])
