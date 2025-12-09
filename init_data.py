from database import Database
from datetime import datetime, timedelta
import random

def initialize_sample_data():
    """Initialize sample data in MongoDB"""
    db = Database()
    
    # Clear existing data
    db.employees.delete_many({})
    db.projects.delete_many({})
    db.org_graph.delete_many({})
    
    # Sample Employees
    departments = ['Engineering', 'Marketing', 'Sales', 'HR', 'Finance']
    positions = ['Manager', 'Senior', 'Junior', 'Lead', 'Associate']
    
    employees = [
        {
            'employee_id': 'EMP001',
            'name': 'Alice Johnson',
            'department': 'Engineering',
            'position': 'Manager',
            'salary': 95000,
            'hire_date': (datetime.now() - timedelta(days=1200)).strftime('%Y-%m-%d'),
            'email': 'alice.j@company.com',
            'phone': '555-0101'
        },
        {
            'employee_id': 'EMP002',
            'name': 'Bob Smith',
            'department': 'Engineering',
            'position': 'Senior Developer',
            'salary': 85000,
            'hire_date': (datetime.now() - timedelta(days=900)).strftime('%Y-%m-%d'),
            'email': 'bob.s@company.com',
            'phone': '555-0102'
        },
        {
            'employee_id': 'EMP003',
            'name': 'Carol White',
            'department': 'Marketing',
            'position': 'Manager',
            'salary': 88000,
            'hire_date': (datetime.now() - timedelta(days=800)).strftime('%Y-%m-%d'),
            'email': 'carol.w@company.com',
            'phone': '555-0103'
        },
        {
            'employee_id': 'EMP004',
            'name': 'David Brown',
            'department': 'Sales',
            'position': 'Lead',
            'salary': 92000,
            'hire_date': (datetime.now() - timedelta(days=600)).strftime('%Y-%m-%d'),
            'email': 'david.b@company.com',
            'phone': '555-0104'
        },
        {
            'employee_id': 'EMP005',
            'name': 'Emma Davis',
            'department': 'HR',
            'position': 'Manager',
            'salary': 82000,
            'hire_date': (datetime.now() - timedelta(days=500)).strftime('%Y-%m-%d'),
            'email': 'emma.d@company.com',
            'phone': '555-0105'
        }
    ]
    
    for emp in employees:
        db.create_employee(emp)
    
    # Sample Projects
    projects = [
        {
            'project_id': 'PRJ001',
            'project_name': 'Website Redesign',
            'description': 'Complete overhaul of company website',
            'team_members': ['EMP001', 'EMP002'],
            'status': 'Active',
            'start_date': (datetime.now() - timedelta(days=60)).strftime('%Y-%m-%d'),
            'budget': 150000,
            'documents': ['design_spec.pdf', 'requirements.doc']
        },
        {
            'project_id': 'PRJ002',
            'project_name': 'Marketing Campaign Q4',
            'description': 'Q4 marketing initiatives',
            'team_members': ['EMP003'],
            'status': 'Active',
            'start_date': (datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d'),
            'budget': 80000,
            'documents': ['campaign_plan.pdf']
        },
        {
            'project_id': 'PRJ003',
            'project_name': 'Sales Training Program',
            'description': 'New employee sales training',
            'team_members': ['EMP004', 'EMP005'],
            'status': 'Completed',
            'start_date': (datetime.now() - timedelta(days=120)).strftime('%Y-%m-%d'),
            'budget': 50000,
            'documents': ['training_manual.pdf']
        }
    ]
    
    for proj in projects:
        db.create_project(proj)
    
    # Sample Organizational Relationships
    relationships = [
        {
            'relationship_id': 'REL001',
            'from_id': 'EMP002',
            'to_id': 'EMP001',
            'relationship_type': 'reports_to',
            'description': 'Bob reports to Alice'
        },
        {
            'relationship_id': 'REL002',
            'from_id': 'EMP001',
            'to_id': 'PRJ001',
            'relationship_type': 'works_on',
            'description': 'Alice works on Website Redesign'
        },
        {
            'relationship_id': 'REL003',
            'from_id': 'EMP002',
            'to_id': 'PRJ001',
            'relationship_type': 'works_on',
            'description': 'Bob works on Website Redesign'
        }
    ]
    
    for rel in relationships:
        db.create_relationship(rel)
    
    print("✓ Sample data initialized successfully!")
    print(f"  - {len(employees)} employees created")
    print(f"  - {len(projects)} projects created")
    print(f"  - {len(relationships)} relationships created")

if __name__ == "__main__":
    initialize_sample_data()
