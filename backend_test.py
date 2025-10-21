import requests
import sys
import json
import os
from datetime import datetime
import tempfile

class AIKnowledgeVaultTester:
    def __init__(self, base_url="https://knowledge-vault-18.preview.emergentagent.com"):
        self.base_url = base_url
        self.token = None
        self.user_id = None
        self.tests_run = 0
        self.tests_passed = 0
        self.test_results = []

    def log_test(self, name, success, details=""):
        """Log test result"""
        self.tests_run += 1
        if success:
            self.tests_passed += 1
            print(f"✅ {name} - PASSED")
        else:
            print(f"❌ {name} - FAILED: {details}")
        
        self.test_results.append({
            "test": name,
            "success": success,
            "details": details
        })

    def run_test(self, name, method, endpoint, expected_status, data=None, files=None):
        """Run a single API test"""
        url = f"{self.base_url}/api/{endpoint}"
        headers = {'Content-Type': 'application/json'}
        if self.token:
            headers['Authorization'] = f'Bearer {self.token}'

        print(f"\n🔍 Testing {name}...")
        print(f"   URL: {url}")
        
        try:
            if files:
                # Remove Content-Type for file uploads
                headers.pop('Content-Type', None)
                
            if method == 'GET':
                response = requests.get(url, headers=headers)
            elif method == 'POST':
                if files:
                    response = requests.post(url, files=files, headers=headers)
                else:
                    response = requests.post(url, json=data, headers=headers)
            elif method == 'DELETE':
                response = requests.delete(url, headers=headers)

            success = response.status_code == expected_status
            
            if success:
                print(f"   Status: {response.status_code} ✅")
                try:
                    response_data = response.json()
                    self.log_test(name, True)
                    return True, response_data
                except:
                    self.log_test(name, True)
                    return True, {}
            else:
                error_detail = f"Expected {expected_status}, got {response.status_code}"
                try:
                    error_response = response.json()
                    error_detail += f" - {error_response.get('detail', '')}"
                except:
                    error_detail += f" - {response.text[:200]}"
                
                print(f"   Status: {response.status_code} ❌")
                print(f"   Error: {error_detail}")
                self.log_test(name, False, error_detail)
                return False, {}

        except Exception as e:
            error_msg = f"Request failed: {str(e)}"
            print(f"   Exception: {error_msg}")
            self.log_test(name, False, error_msg)
            return False, {}

    def test_register(self):
        """Test user registration"""
        timestamp = datetime.now().strftime('%H%M%S')
        test_data = {
            "name": f"Test User {timestamp}",
            "email": f"test{timestamp}@example.com",
            "password": "TestPass123!"
        }
        
        success, response = self.run_test(
            "User Registration",
            "POST",
            "auth/register",
            200,
            data=test_data
        )
        
        if success and 'token' in response:
            self.token = response['token']
            self.user_id = response['user']['id']
            print(f"   Token obtained: {self.token[:20]}...")
            return True
        return False

    def test_login(self):
        """Test user login with existing credentials"""
        # First register a user
        timestamp = datetime.now().strftime('%H%M%S')
        register_data = {
            "name": f"Login Test User {timestamp}",
            "email": f"logintest{timestamp}@example.com",
            "password": "LoginTest123!"
        }
        
        # Register first
        success, _ = self.run_test(
            "Pre-Login Registration",
            "POST",
            "auth/register",
            200,
            data=register_data
        )
        
        if not success:
            return False
            
        # Now test login
        login_data = {
            "email": register_data["email"],
            "password": register_data["password"]
        }
        
        success, response = self.run_test(
            "User Login",
            "POST",
            "auth/login",
            200,
            data=login_data
        )
        
        if success and 'token' in response:
            # Update token for subsequent tests
            self.token = response['token']
            self.user_id = response['user']['id']
            return True
        return False

    def test_auth_me(self):
        """Test getting current user info"""
        success, response = self.run_test(
            "Get Current User",
            "GET",
            "auth/me",
            200
        )
        return success and 'id' in response

    def test_upload_document(self):
        """Test document upload"""
        # Create a test TXT file
        test_content = """This is a test document for the AI Knowledge Vault.
        
        It contains information about artificial intelligence, machine learning, and natural language processing.
        
        AI systems can process and understand human language to provide intelligent responses.
        Machine learning algorithms learn from data to make predictions and decisions.
        Natural language processing enables computers to understand and generate human language.
        
        This document will be used to test the document upload and query functionality."""
        
        # Create temporary file
        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as f:
            f.write(test_content)
            temp_file_path = f.name
        
        try:
            with open(temp_file_path, 'rb') as f:
                files = {'file': ('test_document.txt', f, 'text/plain')}
                success, response = self.run_test(
                    "Document Upload",
                    "POST",
                    "documents/upload",
                    200,
                    files=files
                )
            
            if success:
                print(f"   Document ID: {response.get('document', {}).get('id', 'N/A')}")
                print(f"   Chunks created: {response.get('chunks_created', 'N/A')}")
                return response.get('document', {}).get('id')
            return None
            
        finally:
            # Clean up temp file
            os.unlink(temp_file_path)

    def test_get_documents(self):
        """Test getting user documents"""
        success, response = self.run_test(
            "Get Documents",
            "GET",
            "documents",
            200
        )
        
        if success:
            print(f"   Documents found: {len(response)}")
            return response
        return []

    def test_query_documents(self):
        """Test querying documents"""
        query_data = {
            "query": "What is artificial intelligence and machine learning?"
        }
        
        success, response = self.run_test(
            "Query Documents",
            "POST",
            "query",
            200,
            data=query_data
        )
        
        if success:
            print(f"   Response length: {len(response.get('response', ''))}")
            print(f"   Sources: {response.get('sources', [])}")
            return True
        return False

    def test_get_queries(self):
        """Test getting query history"""
        success, response = self.run_test(
            "Get Query History",
            "GET",
            "queries",
            200
        )
        
        if success:
            print(f"   Queries found: {len(response)}")
            return response
        return []

    def test_get_stats(self):
        """Test getting user statistics"""
        success, response = self.run_test(
            "Get User Stats",
            "GET",
            "stats",
            200
        )
        
        if success:
            print(f"   Documents: {response.get('documents', 0)}")
            print(f"   Queries: {response.get('queries', 0)}")
            print(f"   Storage: {response.get('storage_used', 0)} bytes")
            return True
        return False

    def test_delete_document(self, document_id):
        """Test document deletion"""
        if not document_id:
            self.log_test("Delete Document", False, "No document ID provided")
            return False
            
        success, response = self.run_test(
            "Delete Document",
            "DELETE",
            f"documents/{document_id}",
            200
        )
        return success

    def run_all_tests(self):
        """Run all tests in sequence"""
        print("🚀 Starting AI Knowledge Vault Backend Tests")
        print(f"Base URL: {self.base_url}")
        print("=" * 60)

        # Test authentication flow
        if not self.test_register():
            print("❌ Registration failed, stopping tests")
            return False

        if not self.test_login():
            print("❌ Login failed, stopping tests")
            return False

        if not self.test_auth_me():
            print("❌ Auth verification failed, stopping tests")
            return False

        # Test document operations
        document_id = self.test_upload_document()
        if not document_id:
            print("❌ Document upload failed, stopping tests")
            return False

        documents = self.test_get_documents()
        if not documents:
            print("❌ Get documents failed")

        # Test AI query functionality
        if not self.test_query_documents():
            print("❌ Query documents failed")

        queries = self.test_get_queries()
        if not queries:
            print("❌ Get queries failed")

        if not self.test_get_stats():
            print("❌ Get stats failed")

        # Test document deletion
        if not self.test_delete_document(document_id):
            print("❌ Delete document failed")

        return True

    def print_summary(self):
        """Print test summary"""
        print("\n" + "=" * 60)
        print("📊 TEST SUMMARY")
        print("=" * 60)
        print(f"Tests run: {self.tests_run}")
        print(f"Tests passed: {self.tests_passed}")
        print(f"Tests failed: {self.tests_run - self.tests_passed}")
        print(f"Success rate: {(self.tests_passed/self.tests_run*100):.1f}%")
        
        if self.tests_passed < self.tests_run:
            print("\n❌ FAILED TESTS:")
            for result in self.test_results:
                if not result['success']:
                    print(f"  - {result['test']}: {result['details']}")
        
        return self.tests_passed == self.tests_run

def main():
    tester = AIKnowledgeVaultTester()
    
    try:
        success = tester.run_all_tests()
        tester.print_summary()
        return 0 if success else 1
    except KeyboardInterrupt:
        print("\n\n⚠️ Tests interrupted by user")
        tester.print_summary()
        return 1
    except Exception as e:
        print(f"\n\n💥 Unexpected error: {str(e)}")
        tester.print_summary()
        return 1

if __name__ == "__main__":
    sys.exit(main())