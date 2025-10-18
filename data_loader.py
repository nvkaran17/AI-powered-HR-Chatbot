"""
Data Loader Module
Handles loading and accessing HR data from JSON files
"""

import json
from typing import Dict, Any, Optional, List
from pathlib import Path


class DataLoader:
    """Loads and manages HR data from JSON files"""
    
    def __init__(self, data_dir: str = "data"):
        """
        Initialize DataLoader
        
        Args:
            data_dir: Directory containing data files
        """
        self.data_dir = Path(data_dir)
        self.policies = None
        self.employees = None
    
    def load_all_data(self):
        """Load all data files"""
        self.load_policies()
        self.load_employees()
    
    def load_policies(self) -> Dict[str, Any]:
        """
        Load policies from policies.json
        
        Returns:
            Dictionary containing all HR policies
        """
        policies_file = self.data_dir / "policies.json"
        
        try:
            with open(policies_file, 'r', encoding='utf-8') as f:
                self.policies = json.load(f)
            print(f"✅ Loaded policies from {policies_file}")
            return self.policies
        except FileNotFoundError:
            print(f"⚠️ Warning: {policies_file} not found. Using empty policies.")
            self.policies = {}
            return self.policies
        except json.JSONDecodeError as e:
            print(f"❌ Error parsing {policies_file}: {e}")
            self.policies = {}
            return self.policies
    
    def load_employees(self) -> Dict[str, Any]:
        """
        Load employee data from employees.json
        
        Returns:
            Dictionary containing all employee data
        """
        employees_file = self.data_dir / "employees.json"
        
        try:
            with open(employees_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                # Convert list to dict for faster lookup by user_id
                if isinstance(data, list):
                    self.employees = {emp["user_id"]: emp for emp in data}
                else:
                    self.employees = data
            print(f"✅ Loaded {len(self.employees)} employees from {employees_file}")
            return self.employees
        except FileNotFoundError:
            print(f"⚠️ Warning: {employees_file} not found. Using empty employees.")
            self.employees = {}
            return self.employees
        except json.JSONDecodeError as e:
            print(f"❌ Error parsing {employees_file}: {e}")
            self.employees = {}
            return self.employees
    
    def get_employee(self, user_id: str) -> Optional[Dict[str, Any]]:
        """
        Get employee data by user ID
        
        Args:
            user_id: Employee ID
            
        Returns:
            Employee data dictionary or None if not found
        """
        if self.employees is None:
            self.load_employees()
        
        return self.employees.get(user_id)
    
    def get_policies(self) -> Dict[str, Any]:
        """
        Get all policies
        
        Returns:
            Dictionary of all policies
        """
        if self.policies is None:
            self.load_policies()
        
        return self.policies or {}
    
    def get_policy(self, policy_name: str) -> Optional[Dict[str, Any]]:
        """
        Get specific policy by name
        
        Args:
            policy_name: Name of the policy
            
        Returns:
            Policy data or None if not found
        """
        if self.policies is None:
            self.load_policies()
        
        return self.policies.get(policy_name)
    
    def search_policies(self, keyword: str) -> List[Dict[str, Any]]:
        """
        Search policies by keyword
        
        Args:
            keyword: Keyword to search for
            
        Returns:
            List of matching policies
        """
        if self.policies is None:
            self.load_policies()
        
        keyword_lower = keyword.lower()
        results = []
        
        for policy_name, policy_data in self.policies.items():
            if keyword_lower in policy_name.lower():
                results.append({"name": policy_name, "data": policy_data})
            elif isinstance(policy_data, dict):
                # Search in policy description/content
                policy_str = json.dumps(policy_data).lower()
                if keyword_lower in policy_str:
                    results.append({"name": policy_name, "data": policy_data})
        
        return results
