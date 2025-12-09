import os
from pymongo import MongoClient, ASCENDING
import redis
from dotenv import load_dotenv
import json
from datetime import datetime, timedelta

load_dotenv()

class Database:
    def __init__(self):
        # MongoDB Connection
        self.mongo_client = MongoClient(os.getenv('MONGODB_URI', 'mongodb://localhost:27017/'))
        self.db = self.mongo_client[os.getenv('MONGODB_DB', 'mis_system')]
        self.employees = self.db.employees
        self.projects = self.db.projects
        self.org_graph = self.db.org_graph
        
        # Create indexes
        self.employees.create_index([("employee_id", ASCENDING)], unique=True)
        self.projects.create_index([("project_id", ASCENDING)], unique=True)
        
        # Redis Connection with fallback
        try:
            self.redis_client = redis.Redis(
                host=os.getenv('REDIS_HOST', 'localhost'),
                port=int(os.getenv('REDIS_PORT', 6379)),
                db=int(os.getenv('REDIS_DB', 0)),
                decode_responses=True,
                socket_connect_timeout=2
            )
            self.redis_client.ping()
            self.redis_available = True
        except:
            self.redis_client = None
            self.redis_available = False
        
    def test_connections(self):
        """Test database connections"""
        try:
            self.mongo_client.admin.command('ping')
            if self.redis_available:
                self.redis_client.ping()
                return True, "MongoDB and Redis connections successful"
            else:
                return True, "MongoDB connected (Redis unavailable - caching disabled)"
        except Exception as e:
            return False, str(e)
    
    # Employee CRUD Operations
    def create_employee(self, employee_data):
        """Create new employee"""
        try:
            result = self.employees.insert_one(employee_data)
            self.invalidate_cache('employees_*')
            return True, str(result.inserted_id)
        except Exception as e:
            return False, str(e)
    
    def get_employees(self, filter_dict=None):
        """Get employees with optional filtering"""
        cache_key = f"employees_{json.dumps(filter_dict or {}, sort_keys=True)}"
        
        # Check cache if Redis is available
        if self.redis_available:
            try:
                cached = self.redis_client.get(cache_key)
                if cached:
                    return json.loads(cached)
            except:
                pass
        
        # Query MongoDB
        employees = list(self.employees.find(filter_dict or {}, {'_id': 0}))
        
        # Cache result if Redis is available
        if self.redis_available:
            try:
                self.redis_client.setex(cache_key, 300, json.dumps(employees))
            except:
                pass
        return employees
    
    def update_employee(self, employee_id, update_data):
        """Update employee"""
        try:
            result = self.employees.update_one(
                {'employee_id': employee_id},
                {'$set': update_data}
            )
            self.invalidate_cache('employees_*')
            return True, f"Modified {result.modified_count} record(s)"
        except Exception as e:
            return False, str(e)
    
    def delete_employee(self, employee_id):
        """Delete employee"""
        try:
            result = self.employees.delete_one({'employee_id': employee_id})
            self.invalidate_cache('employees_*')
            return True, f"Deleted {result.deleted_count} record(s)"
        except Exception as e:
            return False, str(e)
    
    # Project CRUD Operations
    def create_project(self, project_data):
        """Create new project"""
        try:
            result = self.projects.insert_one(project_data)
            self.invalidate_cache('projects_*')
            return True, str(result.inserted_id)
        except Exception as e:
            return False, str(e)
    
    def get_projects(self, filter_dict=None):
        """Get projects with optional filtering"""
        cache_key = f"projects_{json.dumps(filter_dict or {}, sort_keys=True)}"
        
        if self.redis_available:
            try:
                cached = self.redis_client.get(cache_key)
                if cached:
                    return json.loads(cached)
            except:
                pass
        
        projects = list(self.projects.find(filter_dict or {}, {'_id': 0}))
        
        if self.redis_available:
            try:
                self.redis_client.setex(cache_key, 300, json.dumps(projects))
            except:
                pass
        return projects
    
    def update_project(self, project_id, update_data):
        """Update project"""
        try:
            result = self.projects.update_one(
                {'project_id': project_id},
                {'$set': update_data}
            )
            self.invalidate_cache('projects_*')
            return True, f"Modified {result.modified_count} record(s)"
        except Exception as e:
            return False, str(e)
    
    def delete_project(self, project_id):
        """Delete project"""
        try:
            result = self.projects.delete_one({'project_id': project_id})
            self.invalidate_cache('projects_*')
            return True, f"Deleted {result.deleted_count} record(s)"
        except Exception as e:
            return False, str(e)
    
    # Organizational Graph Operations
    def create_relationship(self, relationship_data):
        """Create organizational relationship"""
        try:
            result = self.org_graph.insert_one(relationship_data)
            self.invalidate_cache('org_graph_*')
            return True, str(result.inserted_id)
        except Exception as e:
            return False, str(e)
    
    def get_relationships(self, filter_dict=None):
        """Get organizational relationships"""
        cache_key = f"org_graph_{json.dumps(filter_dict or {}, sort_keys=True)}"
        
        if self.redis_available:
            try:
                cached = self.redis_client.get(cache_key)
                if cached:
                    return json.loads(cached)
            except:
                pass
        
        relationships = list(self.org_graph.find(filter_dict or {}, {'_id': 0}))
        
        if self.redis_available:
            try:
                self.redis_client.setex(cache_key, 300, json.dumps(relationships))
            except:
                pass
        return relationships
    
    def delete_relationship(self, relationship_id):
        """Delete relationship"""
        try:
            result = self.org_graph.delete_one({'relationship_id': relationship_id})
            self.invalidate_cache('org_graph_*')
            return True, f"Deleted {result.deleted_count} record(s)"
        except Exception as e:
            return False, str(e)
    
    # Cache Management
    def invalidate_cache(self, pattern):
        """Invalidate cache by pattern"""
        if not self.redis_available:
            return
        try:
            for key in self.redis_client.scan_iter(pattern):
                self.redis_client.delete(key)
        except:
            pass
    
    # Session Management
    def set_session(self, session_id, data, expiry=3600):
        """Store session data in Redis"""
        if not self.redis_available:
            return
        try:
            self.redis_client.setex(f"session_{session_id}", expiry, json.dumps(data))
        except:
            pass
    
    def get_session(self, session_id):
        """Get session data from Redis"""
        if not self.redis_available:
            return None
        try:
            data = self.redis_client.get(f"session_{session_id}")
            return json.loads(data) if data else None
        except:
            return None
    
    def delete_session(self, session_id):
        """Delete session"""
        if not self.redis_available:
            return
        try:
            self.redis_client.delete(f"session_{session_id}")
        except:
            pass
    
    # Dashboard Metrics (Cached)
    def get_dashboard_metrics(self):
        """Get dashboard metrics with caching"""
        cache_key = "dashboard_metrics"
        
        if self.redis_available:
            try:
                cached = self.redis_client.get(cache_key)
                if cached:
                    return json.loads(cached)
            except:
                pass
        
        metrics = {
            'total_employees': self.employees.count_documents({}),
            'total_projects': self.projects.count_documents({}),
            'active_projects': self.projects.count_documents({'status': 'Active'}),
            'departments': len(self.employees.distinct('department'))
        }
        
        if self.redis_available:
            try:
                self.redis_client.setex(cache_key, 60, json.dumps(metrics))
            except:
                pass
        return metrics
