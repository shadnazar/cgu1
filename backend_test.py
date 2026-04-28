#!/usr/bin/env python3
"""
Celesta Glow Backend API Test Suite
Tests all critical backend endpoints as specified in the review request.
"""

import requests
import json
import sys
import time
from datetime import datetime

# Get backend URL from frontend env
BACKEND_URL = "https://design-analysis-5.preview.emergentagent.com/api"

# Test credentials
ADMIN_PASSWORD = "celestaglow2024"
TEST_PHONE = "9876543210"
TEST_EMAIL = "test@celestaglow.com"
TEST_NAME = "Test Customer"

class BackendTester:
    def __init__(self):
        self.session = requests.Session()
        self.admin_token = None
        self.employee_token = None
        self.customer_token = None
        self.test_order_id = None
        self.test_session_id = f"test_session_{int(time.time())}"
        self.results = []
        
    def log_result(self, endpoint, method, status, message, expected_status=200):
        """Log test result"""
        success = status == expected_status or (expected_status == "2xx" and 200 <= status < 300)
        result = {
            "endpoint": f"{method} {endpoint}",
            "status": status,
            "success": success,
            "message": message,
            "expected": expected_status
        }
        self.results.append(result)
        
        status_icon = "✅" if success else "❌"
        print(f"{status_icon} {method} {endpoint} → {status} ({message})")
        
        return success
    
    def test_endpoint(self, method, endpoint, data=None, headers=None, expected_status=200, description=""):
        """Generic endpoint tester"""
        url = f"{BACKEND_URL}{endpoint}"
        
        try:
            if method.upper() == "GET":
                response = self.session.get(url, headers=headers, timeout=10)
            elif method.upper() == "POST":
                response = self.session.post(url, json=data, headers=headers, timeout=10)
            elif method.upper() == "PUT":
                response = self.session.put(url, json=data, headers=headers, timeout=10)
            elif method.upper() == "DELETE":
                response = self.session.delete(url, headers=headers, timeout=10)
            else:
                raise ValueError(f"Unsupported method: {method}")
            
            # Try to parse JSON response
            try:
                response_data = response.json()
                message = description or str(response_data)[:100]
            except:
                message = description or response.text[:100]
            
            return self.log_result(endpoint, method, response.status_code, message, expected_status), response
            
        except requests.exceptions.RequestException as e:
            return self.log_result(endpoint, method, 0, f"Connection error: {str(e)}", expected_status), None
    
    def run_all_tests(self):
        """Run all backend tests in order"""
        print(f"🚀 Starting Celesta Glow Backend API Tests")
        print(f"📡 Backend URL: {BACKEND_URL}")
        print("=" * 60)
        
        # 1. Basic API Health
        self.test_basic_endpoints()
        
        # 2. Products + Niches + Concerns + Categories
        self.test_products_and_catalog()
        
        # 3. Cart + Coupons
        self.test_cart_and_coupons()
        
        # 4. Order flow
        self.test_order_flow()
        
        # 5. Tracking & Analytics
        self.test_tracking_analytics()
        
        # 6. Admin auth + protected routes
        self.test_admin_auth()
        
        # 7. Employee auth
        self.test_employee_auth()
        
        # 8. Customer account
        self.test_customer_auth()
        
        # 9. Referrals
        self.test_referrals()
        
        # 10. Reviews
        self.test_reviews()
        
        # Print summary
        self.print_summary()
    
    def test_basic_endpoints(self):
        """Test basic API endpoints"""
        print("\n📋 1. Basic API Health")
        print("-" * 30)
        
        # Root endpoint
        self.test_endpoint("GET", "/", description="API root")
        
        # Site settings
        self.test_endpoint("GET", "/site-settings", description="Site settings")
    
    def test_products_and_catalog(self):
        """Test products, niches, concerns, categories"""
        print("\n🛍️ 2. Products + Niches + Concerns + Categories")
        print("-" * 50)
        
        # Products endpoints
        self.test_endpoint("GET", "/products", description="All products")
        self.test_endpoint("GET", "/products?niche=anti-aging", description="Anti-aging products")
        self.test_endpoint("GET", "/products?niche=skincare", description="Skincare products")
        self.test_endpoint("GET", "/products?niche=cosmetics", description="Cosmetics products")
        
        # Test single product (try common slugs)
        success, response = self.test_endpoint("GET", "/products/anti-aging-serum", 
                                             expected_status="2xx", description="Single product")
        if not success:
            # Try alternative slug
            self.test_endpoint("GET", "/products/cleanser", expected_status="2xx", description="Single product alt")
        
        # Combos
        self.test_endpoint("GET", "/combos", description="All combos")
        
        # Niches
        self.test_endpoint("GET", "/niches", description="All niches")
        
        # Concerns
        self.test_endpoint("GET", "/concerns", description="All concerns")
        
        # Try to get a concern detail (may not exist)
        self.test_endpoint("GET", "/concerns/anti-aging", expected_status="2xx", description="Concern detail")
        
        # Categories
        self.test_endpoint("GET", "/categories", description="All categories")
        
        # Try category detail
        self.test_endpoint("GET", "/categories/serum", expected_status="2xx", description="Category detail")
    
    def test_cart_and_coupons(self):
        """Test cart validation and coupons"""
        print("\n🛒 3. Cart + Coupons")
        print("-" * 25)
        
        # Public coupons
        self.test_endpoint("GET", "/coupons/public", description="Public coupons")
        
        # Validate coupon
        self.test_endpoint("POST", "/validate-coupon?code=WELCOME50&cart_total=599", 
                          description="Validate WELCOME50 coupon")
        
        # Cart validation
        cart_data = {
            "items": [
                {"product_slug": "anti-aging-serum", "quantity": 1}
            ],
            "coupon_code": None,
            "payment_method": "prepaid"
        }
        self.test_endpoint("POST", "/cart/validate", data=cart_data, description="Cart validation")
        
        # Cart with coupon
        cart_with_coupon = {
            "items": [
                {"product_slug": "anti-aging-serum", "quantity": 1}
            ],
            "coupon_code": "WELCOME50",
            "payment_method": "COD"
        }
        self.test_endpoint("POST", "/cart/validate", data=cart_with_coupon, description="Cart with coupon")
    
    def test_order_flow(self):
        """Test order creation and management"""
        print("\n📦 4. Order Flow")
        print("-" * 20)
        
        # Create order
        order_data = {
            "name": TEST_NAME,
            "phone": TEST_PHONE,
            "house_number": "123",
            "area": "Test Area",
            "pincode": "560001",
            "state": "Karnataka",
            "payment_method": "COD",
            "amount": 599,
            "email": TEST_EMAIL,
            "items": [
                {"slug": "anti-aging-serum", "name": "Anti-Aging Serum", "quantity": 1, "price": 599}
            ]
        }
        
        success, response = self.test_endpoint("POST", "/orders", data=order_data, 
                                             expected_status="2xx", description="Create order")
        
        if success and response:
            try:
                order_response = response.json()
                self.test_order_id = order_response.get("order_id")
                print(f"   📋 Created order: {self.test_order_id}")
            except:
                pass
        
        # Get order (if we have an order ID)
        if self.test_order_id:
            self.test_endpoint("GET", f"/orders/{self.test_order_id}", description="Get order by ID")
            
            # Update order status (will fail without admin auth, but test the endpoint)
            status_update = {"status": "shipped"}
            self.test_endpoint("PUT", f"/orders/{self.test_order_id}/status", 
                             data=status_update, expected_status="4xx", description="Update order status (no auth)")
        
        # Recent orders stats
        self.test_endpoint("GET", "/stats/recent-orders", description="Recent orders count")
    
    def test_tracking_analytics(self):
        """Test tracking and analytics endpoints"""
        print("\n📊 5. Tracking & Analytics")
        print("-" * 30)
        
        # Track visit
        self.test_endpoint("POST", f"/track-visit?page=/&session_id={self.test_session_id}", 
                          description="Track page visit")
        
        # Page visit tracking
        visit_data = {
            "visitor_id": f"visitor_{int(time.time())}",
            "session_id": self.test_session_id,
            "page": "/",
            "user_agent": "Test Agent",
            "screen_width": 1920,
            "screen_height": 1080,
            "timestamp": datetime.now().isoformat()
        }
        self.test_endpoint("POST", "/tracking/page-visit", data=visit_data, description="Page visit tracking")
        
        # Batch tracking
        batch_data = {
            "visitor_id": f"visitor_{int(time.time())}",
            "session_id": self.test_session_id,
            "events": [
                {"action": "click", "data": {"element": "button"}, "timestamp": datetime.now().isoformat()}
            ]
        }
        self.test_endpoint("POST", "/track-batch", data=batch_data, description="Batch tracking")
        
        # Live visitors
        self.test_endpoint("GET", "/live-visitors", description="Live visitors count")
        
        # Claim discount
        discount_data = {
            "phone": TEST_PHONE,
            "session_id": self.test_session_id,
            "page": "/"
        }
        self.test_endpoint("POST", "/claim-discount", data=discount_data, description="Claim discount")
    
    def test_admin_auth(self):
        """Test admin authentication and protected routes"""
        print("\n🔐 6. Admin Authentication")
        print("-" * 35)
        
        # Admin login
        login_data = {"password": ADMIN_PASSWORD}
        success, response = self.test_endpoint("POST", "/admin/login", data=login_data, description="Admin login")
        
        if success and response:
            try:
                login_response = response.json()
                self.admin_token = login_response.get("token")
                print(f"   🔑 Admin token obtained")
            except:
                pass
        
        # Test protected routes with admin token
        if self.admin_token:
            headers = {"X-Admin-Token": self.admin_token}
            
            # Get all orders (admin)
            self.test_endpoint("GET", "/orders", headers=headers, description="Get all orders (admin)")
            
            # Live analytics
            self.test_endpoint("GET", "/admin/analytics/live", headers=headers, description="Live analytics")
            
            # Visitor leads
            self.test_endpoint("GET", "/admin/analytics/leads", headers=headers, description="Visitor leads")
            
            # Employee management
            self.test_endpoint("GET", "/admin/employees", headers=headers, description="Get employees")
            
            # Create employee
            employee_data = {
                "name": "Test Employee",
                "username": "test.employee",
                "permissions": {"orders": True, "customers": True}
            }
            self.test_endpoint("POST", "/admin/employees", data=employee_data, headers=headers, 
                             description="Create employee")
        else:
            print("   ⚠️ Admin token not obtained, skipping protected routes")
    
    def test_employee_auth(self):
        """Test employee authentication"""
        print("\n👥 7. Employee Authentication")
        print("-" * 35)
        
        # Employee login (correct endpoint is /employee/login not /employees/login)
        employee_login = {
            "username": "test.employee",
            "password": "testpass123"
        }
        success, response = self.test_endpoint("POST", "/employee/login", data=employee_login, 
                                             expected_status="2xx", description="Employee login")
        
        if success and response:
            try:
                login_response = response.json()
                self.employee_token = login_response.get("token")
                print(f"   🔑 Employee token obtained")
            except:
                pass
    
    def test_customer_auth(self):
        """Test customer account endpoints"""
        print("\n👤 8. Customer Account")
        print("-" * 25)
        
        # Customer endpoints are admin-only, test admin customer management
        if self.admin_token:
            headers = {"X-Admin-Token": self.admin_token}
            
            # Get all customers (admin)
            self.test_endpoint("GET", "/admin/customers", headers=headers, description="Get all customers (admin)")
            
            # Search customers (admin)
            self.test_endpoint("GET", "/admin/customers/search?q=test", headers=headers, description="Search customers (admin)")
            
            # Get customer by phone (admin)
            self.test_endpoint("GET", f"/admin/customers/{TEST_PHONE}", headers=headers, description="Get customer by phone (admin)")
        else:
            print("   ⚠️ Admin token not available, skipping customer endpoints")
    
    def test_referrals(self):
        """Test referral system"""
        print("\n🎁 9. Referrals")
        print("-" * 20)
        
        # Test referral validation
        self.test_endpoint("POST", "/referral/validate", data={"referral_code": "TEST123"}, 
                          description="Validate referral code")
        
        # Test referral click tracking
        self.test_endpoint("POST", "/referral/track-click", data={"referral_code": "TEST123"}, 
                          description="Track referral click")
        
        # Test referral stats
        self.test_endpoint("GET", f"/referral/stats/{TEST_PHONE}", description="Get referral stats")
        
        # Admin referral endpoints
        if self.admin_token:
            headers = {"X-Admin-Token": self.admin_token}
            self.test_endpoint("GET", "/admin/referrals", headers=headers, description="Get all referrals (admin)")
            self.test_endpoint("GET", "/admin/referrals/TEST123", headers=headers, 
                             expected_status="2xx", description="Get referral details (admin)")
    
    def test_reviews(self):
        """Test reviews endpoints"""
        print("\n⭐ 10. Reviews")
        print("-" * 20)
        
        # Get all reviews (public endpoint)
        self.test_endpoint("GET", "/reviews", description="Get all reviews")
        
        # Admin review endpoints
        if self.admin_token:
            headers = {"X-Admin-Token": self.admin_token}
            self.test_endpoint("GET", "/admin/reviews", headers=headers, description="Get all reviews (admin)")
            
            # Create a review
            review_data = {
                "name": "Test Reviewer",
                "location": "Mumbai",
                "rating": 5,
                "body": "Great product, highly recommended!",
                "tag": "product"
            }
            self.test_endpoint("POST", "/admin/reviews", data=review_data, headers=headers, 
                             description="Create review (admin)")
    
    def print_summary(self):
        """Print test summary"""
        print("\n" + "=" * 60)
        print("📊 TEST SUMMARY")
        print("=" * 60)
        
        total_tests = len(self.results)
        passed_tests = sum(1 for r in self.results if r["success"])
        failed_tests = total_tests - passed_tests
        
        print(f"Total Tests: {total_tests}")
        print(f"✅ Passed: {passed_tests}")
        print(f"❌ Failed: {failed_tests}")
        print(f"Success Rate: {(passed_tests/total_tests*100):.1f}%")
        
        # Group failures by category
        failures = [r for r in self.results if not r["success"]]
        if failures:
            print(f"\n🚨 FAILED ENDPOINTS ({len(failures)}):")
            print("-" * 40)
            for failure in failures:
                print(f"❌ {failure['endpoint']} → {failure['status']} ({failure['message'][:50]}...)")
        
        # Group by status code
        status_counts = {}
        for result in self.results:
            status = result["status"]
            if status not in status_counts:
                status_counts[status] = 0
            status_counts[status] += 1
        
        print(f"\n📈 STATUS CODE BREAKDOWN:")
        print("-" * 30)
        for status, count in sorted(status_counts.items()):
            if status == 0:
                print(f"Connection Error: {count}")
            elif 200 <= status < 300:
                print(f"✅ {status}: {count}")
            elif 400 <= status < 500:
                print(f"⚠️ {status}: {count}")
            elif 500 <= status < 600:
                print(f"🚨 {status}: {count}")
            else:
                print(f"❓ {status}: {count}")
        
        print(f"\n🎯 KEY FINDINGS:")
        print("-" * 20)
        
        # Check critical endpoints
        critical_endpoints = [
            "GET /products",
            "GET /niches", 
            "POST /cart/validate",
            "POST /orders",
            "POST /admin/login"
        ]
        
        critical_failures = []
        for endpoint in critical_endpoints:
            result = next((r for r in self.results if r["endpoint"] == endpoint), None)
            if result and not result["success"]:
                critical_failures.append(endpoint)
        
        if critical_failures:
            print(f"🚨 Critical endpoint failures: {len(critical_failures)}")
            for endpoint in critical_failures:
                print(f"   - {endpoint}")
        else:
            print("✅ All critical endpoints working")
        
        # Check for 5xx errors (server errors)
        server_errors = [r for r in self.results if 500 <= r["status"] < 600]
        if server_errors:
            print(f"🚨 Server errors (5xx): {len(server_errors)}")
            for error in server_errors:
                print(f"   - {error['endpoint']}")
        else:
            print("✅ No server errors detected")
        
        print("\n" + "=" * 60)

if __name__ == "__main__":
    tester = BackendTester()
    tester.run_all_tests()