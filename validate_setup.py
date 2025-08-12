#!/usr/bin/env python3
"""
Validate that the Insure360-GH system is properly set up and ready to run
"""

import os
import sys
import json
from pathlib import Path

class Colors:
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    BLUE = '\033[94m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'

def check_file_exists(filepath: str, description: str) -> bool:
    """Check if a file exists"""
    exists = Path(filepath).exists()
    status = f"{Colors.GREEN}[OK]{Colors.ENDC}" if exists else f"{Colors.RED}[MISSING]{Colors.ENDC}"
    print(f"  {status} {description}")
    return exists

def validate_project_structure():
    """Validate project directory structure"""
    print(f"\n{Colors.BLUE}{Colors.BOLD}Validating Project Structure{Colors.ENDC}")
    
    required_dirs = [
        ("backend", "Backend application"),
        ("frontend", "Frontend application"),
        ("infrastructure", "Infrastructure configs"),
        ("docs", "Documentation"),
        ("tests", "Test suites"),
        ("backend/app", "Backend app module"),
        ("backend/app/models", "Database models"),
        ("backend/app/services", "Business services"),
        ("backend/app/api", "API endpoints"),
        ("frontend/src", "Frontend source"),
        ("frontend/src/app", "Next.js app directory"),
        ("frontend/src/components", "React components")
    ]
    
    all_exist = True
    for dir_path, description in required_dirs:
        exists = Path(dir_path).is_dir()
        status = f"{Colors.GREEN}[OK]{Colors.ENDC}" if exists else f"{Colors.RED}[MISSING]{Colors.ENDC}"
        print(f"  {status} {description}: {dir_path}")
        if not exists:
            all_exist = False
    
    return all_exist

def validate_configuration_files():
    """Validate configuration files"""
    print(f"\n{Colors.BLUE}{Colors.BOLD}Validating Configuration Files{Colors.ENDC}")
    
    config_files = [
        ("docker-compose.yml", "Docker Compose configuration"),
        ("backend/requirements.txt", "Python dependencies"),
        ("backend/Dockerfile", "Backend Docker image"),
        ("backend/.env.example", "Environment variables template"),
        ("frontend/package.json", "Node.js dependencies"),
        ("frontend/Dockerfile", "Frontend Docker image"),
        ("frontend/next.config.js", "Next.js configuration"),
        ("frontend/tsconfig.json", "TypeScript configuration")
    ]
    
    all_exist = True
    for filepath, description in config_files:
        all_exist &= check_file_exists(filepath, description)
    
    return all_exist

def validate_backend_components():
    """Validate backend components"""
    print(f"\n{Colors.BLUE}{Colors.BOLD}Validating Backend Components{Colors.ENDC}")
    
    backend_files = [
        ("backend/app/main.py", "FastAPI application"),
        ("backend/app/core/config.py", "Configuration management"),
        ("backend/app/db/session.py", "Database session"),
        ("backend/app/models/policy.py", "Policy model"),
        ("backend/app/models/contract_group.py", "Contract Group model"),
        ("backend/app/models/ifrs17.py", "IFRS17 models"),
        ("backend/app/services/ifrs17/grouping.py", "Grouping service"),
        ("backend/app/services/ifrs17/csm.py", "CSM service"),
        ("backend/app/services/ifrs17/discounting.py", "Discounting service"),
        ("backend/app/services/solvency/nic_solvency.py", "NIC Solvency service"),
        ("backend/app/api/v1/endpoints/quotes.py", "Quotes API"),
        ("backend/app/api/v1/endpoints/ifrs17.py", "IFRS17 API")
    ]
    
    all_exist = True
    for filepath, description in backend_files:
        all_exist &= check_file_exists(filepath, description)
    
    return all_exist

def validate_frontend_components():
    """Validate frontend components"""
    print(f"\n{Colors.BLUE}{Colors.BOLD}Validating Frontend Components{Colors.ENDC}")
    
    frontend_files = [
        ("frontend/src/app/layout.tsx", "App layout"),
        ("frontend/src/app/page.tsx", "Dashboard page"),
        ("frontend/src/app/globals.css", "Global styles")
    ]
    
    all_exist = True
    for filepath, description in frontend_files:
        all_exist &= check_file_exists(filepath, description)
    
    return all_exist

def validate_test_infrastructure():
    """Validate test infrastructure"""
    print(f"\n{Colors.BLUE}{Colors.BOLD}Validating Test Infrastructure{Colors.ENDC}")
    
    test_files = [
        ("backend/tests/test_ifrs17_engine.py", "IFRS17 engine tests"),
        ("backend/scripts/initialize_demo_data.py", "Demo data script"),
        ("test_system.py", "System integration tests"),
        ("start_system.bat", "Windows startup script"),
        ("start_system.sh", "Linux/Mac startup script")
    ]
    
    all_exist = True
    for filepath, description in test_files:
        all_exist &= check_file_exists(filepath, description)
    
    return all_exist

def validate_documentation():
    """Validate documentation"""
    print(f"\n{Colors.BLUE}{Colors.BOLD}Validating Documentation{Colors.ENDC}")
    
    doc_files = [
        ("README.md", "Main documentation"),
        ("PROJECT_UNDERSTANDING.md", "Project understanding"),
        ("IMPLEMENTATION_LOG.md", "Implementation log"),
        ("PROJECT_COMPLETION_SUMMARY.md", "Completion summary"),
        ("QUICK_START_GUIDE.md", "Quick start guide"),
        ("ERD.md", "Entity relationship diagram"),
        ("Insure360-GH_Spec.md", "Business specifications"),
        ("openapi.yaml", "API specifications")
    ]
    
    all_exist = True
    for filepath, description in doc_files:
        all_exist &= check_file_exists(filepath, description)
    
    return all_exist

def check_docker_status():
    """Check Docker status"""
    print(f"\n{Colors.BLUE}{Colors.BOLD}Checking Docker Status{Colors.ENDC}")
    
    import subprocess
    
    try:
        result = subprocess.run(
            ["docker", "--version"],
            capture_output=True,
            text=True,
            timeout=5
        )
        if result.returncode == 0:
            version = result.stdout.strip()
            print(f"  {Colors.GREEN}[OK]{Colors.ENDC} Docker installed: {version}")
            return True
        else:
            print(f"  {Colors.RED}[FAIL]{Colors.ENDC} Docker not working properly")
            return False
    except Exception as e:
        print(f"  {Colors.RED}[FAIL]{Colors.ENDC} Docker not found: {str(e)}")
        return False

def generate_summary(results: dict):
    """Generate validation summary"""
    print(f"\n{Colors.BLUE}{'='*60}{Colors.ENDC}")
    print(f"{Colors.BLUE}{Colors.BOLD}VALIDATION SUMMARY{Colors.ENDC}")
    print(f"{Colors.BLUE}{'='*60}{Colors.ENDC}")
    
    total_checks = len(results)
    passed_checks = sum(1 for v in results.values() if v)
    
    print(f"\nTotal Checks: {total_checks}")
    print(f"{Colors.GREEN}Passed: {passed_checks}{Colors.ENDC}")
    print(f"{Colors.RED}Failed: {total_checks - passed_checks}{Colors.ENDC}")
    
    if passed_checks == total_checks:
        print(f"\n{Colors.GREEN}{Colors.BOLD}[SUCCESS] SYSTEM IS READY TO RUN!{Colors.ENDC}")
        print("\nTo start the system, run:")
        print(f"  {Colors.BLUE}Windows: .\\start_system.bat{Colors.ENDC}")
        print(f"  {Colors.BLUE}Linux/Mac: ./start_system.sh{Colors.ENDC}")
        print("\nThen access:")
        print(f"  Frontend: {Colors.BLUE}http://localhost:3000{Colors.ENDC}")
        print(f"  API Docs: {Colors.BLUE}http://localhost:8000/api/v1/docs{Colors.ENDC}")
        print("\nLogin with:")
        print(f"  Username: {Colors.GREEN}admin{Colors.ENDC}")
        print(f"  Password: {Colors.GREEN}admin123{Colors.ENDC}")
    else:
        print(f"\n{Colors.YELLOW}{Colors.BOLD}[WARNING] SOME COMPONENTS ARE MISSING{Colors.ENDC}")
        print("\nMissing components:")
        for component, passed in results.items():
            if not passed:
                print(f"  {Colors.RED}* {component}{Colors.ENDC}")
        print("\nPlease ensure all components are properly created.")

def main():
    """Main validation"""
    print(f"\n{Colors.BOLD}")
    print("="*60)
    print("          INSURE360-GH SETUP VALIDATION")
    print("="*60)
    print(f"{Colors.ENDC}")
    
    results = {
        "Project Structure": validate_project_structure(),
        "Configuration Files": validate_configuration_files(),
        "Backend Components": validate_backend_components(),
        "Frontend Components": validate_frontend_components(),
        "Test Infrastructure": validate_test_infrastructure(),
        "Documentation": validate_documentation(),
        "Docker": check_docker_status()
    }
    
    generate_summary(results)
    
    return 0 if all(results.values()) else 1

if __name__ == "__main__":
    sys.exit(main())