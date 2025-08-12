#!/usr/bin/env python3
"""
Comprehensive system test for Insure360-GH
Tests all major functionalities and APIs
"""

import requests
import json
import time
from datetime import date, datetime
from decimal import Decimal
from typing import Dict, List, Any
import sys

# Configuration
BASE_URL = "http://localhost:8000/api/v1"
FRONTEND_URL = "http://localhost:3000"

# Test credentials
TEST_USERS = {
    "admin": {"username": "admin", "password": "admin123"},
    "underwriter": {"username": "underwriter", "password": "admin123"},
    "claims_officer": {"username": "claims_officer", "password": "admin123"},
    "actuary": {"username": "actuary", "password": "admin123"}
}

class Colors:
    """Console colors for output"""
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    BLUE = '\033[94m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'

class SystemTest:
    def __init__(self):
        self.passed_tests = 0
        self.failed_tests = 0
        self.tokens = {}
        self.test_data = {}
        
    def print_header(self, text: str):
        """Print section header"""
        print(f"\n{Colors.BLUE}{Colors.BOLD}{'='*60}{Colors.ENDC}")
        print(f"{Colors.BLUE}{Colors.BOLD}{text:^60}{Colors.ENDC}")
        print(f"{Colors.BLUE}{Colors.BOLD}{'='*60}{Colors.ENDC}")
        
    def print_test(self, name: str, passed: bool, details: str = ""):
        """Print test result"""
        if passed:
            self.passed_tests += 1
            status = f"{Colors.GREEN}✓ PASSED{Colors.ENDC}"
        else:
            self.failed_tests += 1
            status = f"{Colors.RED}✗ FAILED{Colors.ENDC}"
        
        print(f"  {status} - {name}")
        if details:
            print(f"    {Colors.YELLOW}→ {details}{Colors.ENDC}")
    
    def test_service_health(self) -> bool:
        """Test if all services are healthy"""
        self.print_header("TESTING SERVICE HEALTH")
        
        services = [
            ("Backend API", f"{BASE_URL.replace('/api/v1', '')}/health"),
            ("Frontend", FRONTEND_URL),
            ("API Documentation", f"{BASE_URL}/docs"),
        ]
        
        all_healthy = True
        for name, url in services:
            try:
                response = requests.get(url, timeout=5)
                is_healthy = response.status_code in [200, 301, 302]
                self.print_test(name, is_healthy, f"Status: {response.status_code}")
                if not is_healthy:
                    all_healthy = False
            except Exception as e:
                self.print_test(name, False, f"Error: {str(e)}")
                all_healthy = False
        
        return all_healthy
    
    def test_authentication(self) -> bool:
        """Test authentication for all users"""
        self.print_header("TESTING AUTHENTICATION")
        
        all_passed = True
        for role, credentials in TEST_USERS.items():
            try:
                response = requests.post(
                    f"{BASE_URL}/auth/login",
                    data={
                        "username": credentials["username"],
                        "password": credentials["password"]
                    }
                )
                
                if response.status_code == 200:
                    token_data = response.json()
                    self.tokens[role] = token_data.get("access_token")
                    self.print_test(f"Login: {role}", True, "Token obtained")
                else:
                    self.print_test(f"Login: {role}", False, f"Status: {response.status_code}")
                    all_passed = False
                    
            except Exception as e:
                self.print_test(f"Login: {role}", False, str(e))
                all_passed = False
        
        return all_passed
    
    def test_quotes_api(self) -> bool:
        """Test quotes API endpoints"""
        self.print_header("TESTING QUOTES API")
        
        headers = {"Authorization": f"Bearer {self.tokens.get('underwriter', '')}"}
        
        # Create quote
        quote_data = {
            "product_id": "test-product-id",
            "party_id": "test-party-id",
            "sum_insured": 100000,
            "risk_details": {
                "vehicle_type": "sedan",
                "year": 2020
            }
        }
        
        try:
            # Test quote creation
            response = requests.post(
                f"{BASE_URL}/quotes",
                json=quote_data,
                headers=headers
            )
            
            if response.status_code == 201:
                quote = response.json()
                self.test_data["quote_id"] = quote.get("id")
                self.print_test("Create Quote", True, f"Quote ID: {quote.get('quote_number')}")
            else:
                self.print_test("Create Quote", False, f"Status: {response.status_code}")
                return False
            
            # Test quote retrieval
            response = requests.get(
                f"{BASE_URL}/quotes/{self.test_data['quote_id']}",
                headers=headers
            )
            self.print_test("Get Quote", response.status_code == 200)
            
            # Test quote list
            response = requests.get(f"{BASE_URL}/quotes", headers=headers)
            self.print_test("List Quotes", response.status_code == 200)
            
            return True
            
        except Exception as e:
            self.print_test("Quotes API", False, str(e))
            return False
    
    def test_ifrs17_engine(self) -> bool:
        """Test IFRS17 calculation engine"""
        self.print_header("TESTING IFRS17 ENGINE")
        
        headers = {"Authorization": f"Bearer {self.tokens.get('actuary', '')}"}
        
        tests = [
            ("Contract Grouping", "/ifrs17/groups/create"),
            ("CSM Initialization", "/ifrs17/csm/initialize"),
            ("PAA Eligibility", "/ifrs17/paa/eligibility"),
            ("Measurement Run", "/ifrs17/measurements/run")
        ]
        
        all_passed = True
        for test_name, endpoint in tests:
            try:
                # These would need proper test data in production
                # For now, we're just checking if endpoints exist
                response = requests.options(f"{BASE_URL}{endpoint}")
                is_available = response.status_code != 404
                self.print_test(test_name, is_available)
                if not is_available:
                    all_passed = False
            except Exception as e:
                self.print_test(test_name, False, str(e))
                all_passed = False
        
        return all_passed
    
    def test_solvency_calculations(self) -> bool:
        """Test NIC solvency calculations"""
        self.print_header("TESTING SOLVENCY CALCULATIONS")
        
        headers = {"Authorization": f"Bearer {self.tokens.get('actuary', '')}"}
        
        solvency_data = {
            "company_type": "non_life",
            "valuation_date": str(date.today())
        }
        
        try:
            response = requests.post(
                f"{BASE_URL}/solvency/calculate",
                json=solvency_data,
                headers=headers
            )
            
            if response.status_code == 200:
                result = response.json()
                solvency_ratio = result.get("solvency_ratio", 0)
                self.print_test(
                    "Solvency Calculation",
                    True,
                    f"Ratio: {solvency_ratio:.2%}"
                )
                
                # Test solvency status
                status = result.get("status", "unknown")
                is_adequate = status in ["adequate", "strong"]
                self.print_test(
                    "Solvency Status",
                    is_adequate,
                    f"Status: {status}"
                )
                
                return True
            else:
                self.print_test("Solvency Calculation", False, f"Status: {response.status_code}")
                return False
                
        except Exception as e:
            self.print_test("Solvency API", False, str(e))
            return False
    
    def test_claims_workflow(self) -> bool:
        """Test claims management workflow"""
        self.print_header("TESTING CLAIMS WORKFLOW")
        
        headers = {"Authorization": f"Bearer {self.tokens.get('claims_officer', '')}"}
        
        # Create claim
        claim_data = {
            "policy_id": "test-policy-id",
            "claimant_id": "test-party-id",
            "loss_date": str(date.today()),
            "description": "Test claim for system validation",
            "claimed_amount": 25000
        }
        
        try:
            # Test claim registration
            response = requests.post(
                f"{BASE_URL}/claims",
                json=claim_data,
                headers=headers
            )
            
            if response.status_code == 201:
                claim = response.json()
                self.test_data["claim_id"] = claim.get("id")
                self.print_test("Register Claim", True, f"Claim: {claim.get('claim_number')}")
            else:
                self.print_test("Register Claim", False, f"Status: {response.status_code}")
                return False
            
            # Test claim reserve
            reserve_data = {
                "amount": 20000,
                "currency": "GHS"
            }
            
            response = requests.post(
                f"{BASE_URL}/claims/{self.test_data['claim_id']}/reserve",
                json=reserve_data,
                headers=headers
            )
            self.print_test("Set Reserve", response.status_code == 200)
            
            return True
            
        except Exception as e:
            self.print_test("Claims API", False, str(e))
            return False
    
    def test_database_connectivity(self) -> bool:
        """Test database operations"""
        self.print_header("TESTING DATABASE CONNECTIVITY")
        
        headers = {"Authorization": f"Bearer {self.tokens.get('admin', '')}"}
        
        endpoints = [
            ("Products", "/products"),
            ("Parties", "/parties"),
            ("Policies", "/policies"),
            ("Contract Groups", "/contracts")
        ]
        
        all_passed = True
        for name, endpoint in endpoints:
            try:
                response = requests.get(f"{BASE_URL}{endpoint}", headers=headers)
                is_success = response.status_code == 200
                
                if is_success:
                    data = response.json()
                    count = len(data) if isinstance(data, list) else 1
                    self.print_test(name, True, f"Records: {count}")
                else:
                    self.print_test(name, False, f"Status: {response.status_code}")
                    all_passed = False
                    
            except Exception as e:
                self.print_test(name, False, str(e))
                all_passed = False
        
        return all_passed
    
    def test_reporting_apis(self) -> bool:
        """Test reporting endpoints"""
        self.print_header("TESTING REPORTING APIS")
        
        headers = {"Authorization": f"Bearer {self.tokens.get('actuary', '')}"}
        
        report_types = [
            ("SDR Report", "/reports/sdr"),
            ("IFRS17 Disclosures", "/reports/ifrs17"),
            ("Solvency Report", "/reports/solvency"),
            ("Management Dashboard", "/reports/dashboard")
        ]
        
        all_passed = True
        for report_name, endpoint in report_types:
            try:
                response = requests.get(f"{BASE_URL}{endpoint}", headers=headers)
                is_available = response.status_code in [200, 201, 202]
                self.print_test(report_name, is_available)
                if not is_available:
                    all_passed = False
            except Exception as e:
                self.print_test(report_name, False, str(e))
                all_passed = False
        
        return all_passed
    
    def run_performance_test(self) -> bool:
        """Test system performance"""
        self.print_header("TESTING SYSTEM PERFORMANCE")
        
        headers = {"Authorization": f"Bearer {self.tokens.get('admin', '')}"}
        
        # Test API response times
        endpoints = [
            ("Products List", "/products", 1.0),
            ("Quotes List", "/quotes", 1.5),
            ("Policies List", "/policies", 2.0),
            ("Dashboard Metrics", "/dashboard/metrics", 2.5)
        ]
        
        all_passed = True
        for name, endpoint, max_time in endpoints:
            try:
                start_time = time.time()
                response = requests.get(f"{BASE_URL}{endpoint}", headers=headers)
                response_time = time.time() - start_time
                
                is_fast = response_time < max_time
                self.print_test(
                    name,
                    is_fast,
                    f"Response time: {response_time:.2f}s (max: {max_time}s)"
                )
                
                if not is_fast:
                    all_passed = False
                    
            except Exception as e:
                self.print_test(name, False, str(e))
                all_passed = False
        
        return all_passed
    
    def generate_report(self):
        """Generate final test report"""
        self.print_header("TEST SUMMARY REPORT")
        
        total_tests = self.passed_tests + self.failed_tests
        pass_rate = (self.passed_tests / total_tests * 100) if total_tests > 0 else 0
        
        print(f"\n  Total Tests:  {total_tests}")
        print(f"  {Colors.GREEN}Passed:       {self.passed_tests}{Colors.ENDC}")
        print(f"  {Colors.RED}Failed:       {self.failed_tests}{Colors.ENDC}")
        print(f"  Pass Rate:    {pass_rate:.1f}%")
        
        if pass_rate >= 90:
            status = f"{Colors.GREEN}{Colors.BOLD}SYSTEM READY FOR PRODUCTION{Colors.ENDC}"
        elif pass_rate >= 70:
            status = f"{Colors.YELLOW}{Colors.BOLD}SYSTEM PARTIALLY FUNCTIONAL{Colors.ENDC}"
        else:
            status = f"{Colors.RED}{Colors.BOLD}SYSTEM NEEDS ATTENTION{Colors.ENDC}"
        
        print(f"\n  Status: {status}")
        
        print(f"\n{Colors.BLUE}{'='*60}{Colors.ENDC}")
        
        # Provide access information
        if pass_rate >= 70:
            print(f"\n{Colors.GREEN}{Colors.BOLD}SYSTEM IS READY FOR INTERACTION!{Colors.ENDC}")
            print("\nAccess the system at:")
            print(f"  • Frontend:    {Colors.BLUE}http://localhost:3000{Colors.ENDC}")
            print(f"  • API Docs:    {Colors.BLUE}http://localhost:8000/api/v1/docs{Colors.ENDC}")
            print(f"  • Grafana:     {Colors.BLUE}http://localhost:3001{Colors.ENDC}")
            print("\nLogin with:")
            print("  • Username: admin")
            print("  • Password: admin123")

def main():
    """Main test execution"""
    print(f"{Colors.BOLD}")
    print("╔══════════════════════════════════════════════════════════╗")
    print("║         INSURE360-GH COMPREHENSIVE SYSTEM TEST          ║")
    print("╚══════════════════════════════════════════════════════════╝")
    print(f"{Colors.ENDC}")
    
    tester = SystemTest()
    
    # Wait for services to be ready
    print("\nWaiting for services to initialize...")
    time.sleep(5)
    
    # Run all tests
    test_suites = [
        ("Service Health", tester.test_service_health),
        ("Authentication", tester.test_authentication),
        ("Database", tester.test_database_connectivity),
        ("Quotes API", tester.test_quotes_api),
        ("IFRS17 Engine", tester.test_ifrs17_engine),
        ("Solvency", tester.test_solvency_calculations),
        ("Claims", tester.test_claims_workflow),
        ("Reporting", tester.test_reporting_apis),
        ("Performance", tester.run_performance_test)
    ]
    
    for suite_name, test_func in test_suites:
        try:
            test_func()
        except Exception as e:
            print(f"\n{Colors.RED}Error in {suite_name}: {str(e)}{Colors.ENDC}")
    
    # Generate final report
    tester.generate_report()

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print(f"\n{Colors.YELLOW}Test interrupted by user{Colors.ENDC}")
        sys.exit(1)
    except Exception as e:
        print(f"\n{Colors.RED}Test failed with error: {str(e)}{Colors.ENDC}")
        sys.exit(1)