"""
HRMS Integration Adapter
Abstraction layer for connecting to external HRMS database/APIs
"""

from typing import Dict, Any, Optional
import httpx
import os
from data_loader import DataLoader


class HRMSAdapter:
    """
    Adapter for HRMS integration
    
    This class provides a unified interface for data access.
    In standalone mode, it uses local data.
    In integrated mode, it fetches from HRMS APIs.
    """
    
    def __init__(self, data_loader: DataLoader):
        """
        Initialize HRMS Adapter
        
        Args:
            data_loader: Local data loader for standalone mode
        """
        self.data_loader = data_loader
        self.hrms_api_url = os.getenv("HRMS_API_URL", None)
        self.hrms_api_key = os.getenv("HRMS_API_KEY", None)
        self.integration_mode = self.hrms_api_url is not None
        
        if self.integration_mode:
            print(f"🔌 HRMS Integration Mode: Enabled")
            print(f"📡 HRMS API URL: {self.hrms_api_url}")
        else:
            print(f"🏠 Standalone Mode: Using local data")
    
    async def get_employee_data(self, user_id: str) -> Optional[Dict[str, Any]]:
        """
        Get employee data from HRMS or local storage
        
        Args:
            user_id: Employee ID
            
        Returns:
            Employee data dictionary
        """
        if self.integration_mode:
            return await self._fetch_employee_from_hrms(user_id)
        else:
            return self.data_loader.get_employee(user_id)
    
    async def get_leave_balance(self, user_id: str) -> Optional[Dict[str, Any]]:
        """
        Get leave balance from HRMS or local storage
        
        Args:
            user_id: Employee ID
            
        Returns:
            Leave balance data
        """
        if self.integration_mode:
            return await self._fetch_leave_balance_from_hrms(user_id)
        else:
            employee = self.data_loader.get_employee(user_id)
            return employee.get("leave_balance") if employee else None
    
    async def get_attendance_data(self, user_id: str) -> Optional[Dict[str, Any]]:
        """
        Get attendance data from HRMS or local storage
        
        Args:
            user_id: Employee ID
            
        Returns:
            Attendance data
        """
        if self.integration_mode:
            return await self._fetch_attendance_from_hrms(user_id)
        else:
            employee = self.data_loader.get_employee(user_id)
            return employee.get("attendance") if employee else None
    
    async def get_performance_data(self, user_id: str) -> Optional[Dict[str, Any]]:
        """
        Get performance review data from HRMS or local storage
        
        Args:
            user_id: Employee ID
            
        Returns:
            Performance data
        """
        if self.integration_mode:
            return await self._fetch_performance_from_hrms(user_id)
        else:
            employee = self.data_loader.get_employee(user_id)
            return employee.get("performance") if employee else None
    
    def get_policy_data(self, policy_name: Optional[str] = None) -> Dict[str, Any]:
        """
        Get policy data (always from local knowledge base)
        
        Args:
            policy_name: Specific policy name or None for all
            
        Returns:
            Policy data
        """
        if policy_name:
            return self.data_loader.get_policy(policy_name) or {}
        return self.data_loader.get_policies()
    
    # HRMS API Integration Methods (Template for future integration)
    
    async def _fetch_employee_from_hrms(self, user_id: str) -> Optional[Dict[str, Any]]:
        """
        Fetch employee data from HRMS API
        
        Args:
            user_id: Employee ID
            
        Returns:
            Employee data from HRMS
        """
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.get(
                    f"{self.hrms_api_url}/api/employees/{user_id}",
                    headers={"Authorization": f"Bearer {self.hrms_api_key}"}
                )
                response.raise_for_status()
                return response.json()
        except Exception as e:
            print(f"⚠️ HRMS API Error (employee): {e}. Falling back to local data.")
            return self.data_loader.get_employee(user_id)
    
    async def _fetch_leave_balance_from_hrms(self, user_id: str) -> Optional[Dict[str, Any]]:
        """
        Fetch leave balance from HRMS API
        
        Args:
            user_id: Employee ID
            
        Returns:
            Leave balance from HRMS
        """
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.get(
                    f"{self.hrms_api_url}/api/employees/{user_id}/leave-balance",
                    headers={"Authorization": f"Bearer {self.hrms_api_key}"}
                )
                response.raise_for_status()
                return response.json()
        except Exception as e:
            print(f"⚠️ HRMS API Error (leave): {e}. Falling back to local data.")
            employee = self.data_loader.get_employee(user_id)
            return employee.get("leave_balance") if employee else None
    
    async def _fetch_attendance_from_hrms(self, user_id: str) -> Optional[Dict[str, Any]]:
        """
        Fetch attendance data from HRMS API
        
        Args:
            user_id: Employee ID
            
        Returns:
            Attendance data from HRMS
        """
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.get(
                    f"{self.hrms_api_url}/api/employees/{user_id}/attendance",
                    headers={"Authorization": f"Bearer {self.hrms_api_key}"}
                )
                response.raise_for_status()
                return response.json()
        except Exception as e:
            print(f"⚠️ HRMS API Error (attendance): {e}. Falling back to local data.")
            employee = self.data_loader.get_employee(user_id)
            return employee.get("attendance") if employee else None
    
    async def _fetch_performance_from_hrms(self, user_id: str) -> Optional[Dict[str, Any]]:
        """
        Fetch performance data from HRMS API
        
        Args:
            user_id: Employee ID
            
        Returns:
            Performance data from HRMS
        """
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.get(
                    f"{self.hrms_api_url}/api/employees/{user_id}/performance",
                    headers={"Authorization": f"Bearer {self.hrms_api_key}"}
                )
                response.raise_for_status()
                return response.json()
        except Exception as e:
            print(f"⚠️ HRMS API Error (performance): {e}. Falling back to local data.")
            employee = self.data_loader.get_employee(user_id)
            return employee.get("performance") if employee else None
