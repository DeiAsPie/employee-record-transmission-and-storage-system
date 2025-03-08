from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional
from email_validator import validate_email, EmailNotValidError


@dataclass
class Employee:
    """Data class representing an employee record."""
    employee_id: str
    name: str
    email: str
    department: str
    designation: str
    salary: float
    date_of_joining: datetime
    
    def __post_init__(self):
        """Validate employee data after initialization."""
        # Validate employee ID
        if not self.employee_id or not isinstance(self.employee_id, str):
            raise ValueError("Employee ID must be a non-empty string")
        
        # Validate name
        if not self.name or not isinstance(self.name, str):
            raise ValueError("Name must be a non-empty string")
        
        # Validate email
        try:
            validate_email(self.email)
        except EmailNotValidError:
            raise ValueError(f"Invalid email format: {self.email}")
        
        # Validate department
        if not self.department or not isinstance(self.department, str):
            raise ValueError("Department must be a non-empty string")
        
        # Validate designation
        if not self.designation or not isinstance(self.designation, str):
            raise ValueError("Designation must be a non-empty string")
        
        # Validate salary
        if not isinstance(self.salary, (int, float)) or self.salary < 0:
            raise ValueError("Salary must be a positive number")
        
        # Ensure date_of_joining is a datetime object
        if not isinstance(self.date_of_joining, datetime):
            try:
                self.date_of_joining = datetime.fromisoformat(self.date_of_joining)
            except (ValueError, TypeError):
                raise ValueError("Invalid date format for date_of_joining")
    
    def to_dict(self):
        """Convert employee object to dictionary."""
        return {
            'employee_id': self.employee_id,
            'name': self.name,
            'email': self.email,
            'department': self.department,
            'designation': self.designation,
            'salary': self.salary,
            'date_of_joining': self.date_of_joining.isoformat() if isinstance(self.date_of_joining, datetime) else self.date_of_joining
        }
