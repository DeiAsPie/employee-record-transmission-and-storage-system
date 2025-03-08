import asyncio
import logging
from datetime import datetime
import sys
from pathlib import Path
import uvicorn
from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.responses import JSONResponse
from pydantic import BaseModel, EmailStr, validator
from typing import List, Dict, Any, Optional
import time
import aiomysql
import contextlib
from contextlib import asynccontextmanager
import os

# Add parent directory to path to import our modules
sys.path.append(str(Path(__file__).parent.parent))

from models.employee import Employee
from utils.decorators import log_execution_time, error_handler

# Configure logging
logging.basicConfig(
    level=logging.INFO, 
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Get database config from environment variables
DB_HOST = os.environ.get('DB_HOST', 'localhost')
DB_PORT = int(os.environ.get('DB_PORT', 3306))
DB_USER = os.environ.get('DB_USER', 'root')
DB_PASSWORD = os.environ.get('DB_PASSWORD', 'password')
DB_NAME = os.environ.get('DB_NAME', 'employee_db')

# Pydantic model for request validation
class EmployeeCreate(BaseModel):
    employee_id: str
    name: str
    email: EmailStr
    department: str
    designation: str
    salary: float
    date_of_joining: str
    
    @validator('date_of_joining')
    def validate_date(cls, v):
        try:
            return datetime.fromisoformat(v)
        except (ValueError, TypeError):
            raise ValueError("Invalid date format, expected ISO format")

# Database connection pool
pool = None

async def initialize_db():
    """Initialize the database connection pool."""
    global pool
    try:
        pool = await aiomysql.create_pool(
            host=DB_HOST,
            port=DB_PORT,
            user=DB_USER,
            password=DB_PASSWORD,
            db=DB_NAME,
            autocommit=False,
            minsize=5,
            maxsize=20
        )
        logger.info(f"Database connection pool initialized - Connected to {DB_HOST}:{DB_PORT}")
        
        # Create tables if they don't exist
        await create_tables()
        
    except Exception as e:
        logger.error(f"Failed to initialize database: {str(e)}")
        raise

async def create_tables():
    """Create database tables if they don't exist."""
    async with get_db_connection() as conn:
        async with conn.cursor() as cursor:
            await cursor.execute("""
                CREATE TABLE IF NOT EXISTS employees (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    employee_id VARCHAR(50) UNIQUE NOT NULL,
                    name VARCHAR(100) NOT NULL,
                    email VARCHAR(100) UNIQUE NOT NULL,
                    department VARCHAR(50) NOT NULL,
                    designation VARCHAR(50) NOT NULL,
                    salary DECIMAL(10, 2) NOT NULL,
                    date_of_joining DATE NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
                )
            """)
            await conn.commit()
            logger.info("Database tables initialized")

@asynccontextmanager
async def get_db_connection():
    """Get a connection from the connection pool."""
    global pool
    if pool is None:
        await initialize_db()
    
    conn = await pool.acquire()
    try:
        yield conn
    finally:
        pool.release(conn)

# Initialize FastAPI app
app = FastAPI(title="Employee Record API", version="1.0.0")

@app.on_event("startup")
async def startup():
    """Initialize resources on startup."""
    await initialize_db()

@app.on_event("shutdown")
async def shutdown():
    """Clean up resources on shutdown."""
    global pool
    if pool:
        pool.close()
        await pool.wait_closed()

def validation_decorator(func):
    """Decorator to validate employee data."""
    async def wrapper(employee_data: EmployeeCreate):
        # Data is already validated by Pydantic
        # Additional custom validation can be added here
        logger.info(f"Validating employee record: {employee_data.employee_id}")
        return await func(employee_data)
    return wrapper

@app.post("/api/employees", status_code=status.HTTP_201_CREATED)
@validation_decorator
@log_execution_time
@error_handler
async def create_employee(employee_data: EmployeeCreate):
    """Create a new employee record."""
    try:
        # Convert Pydantic model to our dataclass
        employee = Employee(
            employee_id=employee_data.employee_id,
            name=employee_data.name,
            email=employee_data.email,
            department=employee_data.department,
            designation=employee_data.designation,
            salary=employee_data.salary,
            date_of_joining=employee_data.date_of_joining
        )
        
        async with get_db_connection() as conn:
            async with conn.cursor() as cursor:
                try:
                    await cursor.execute("""
                        INSERT INTO employees 
                        (employee_id, name, email, department, designation, salary, date_of_joining)
                        VALUES (%s, %s, %s, %s, %s, %s, %s)
                    """, (
                        employee.employee_id,
                        employee.name,
                        employee.email,
                        employee.department,
                        employee.designation,
                        employee.salary,
                        employee.date_of_joining
                    ))
                    await conn.commit()
                    logger.info(f"Employee record created: {employee.employee_id}")
                    return {"status": "success", "message": "Employee record created", "employee_id": employee.employee_id}
                except Exception as e:
                    await conn.rollback()
                    # Check for duplicate key error
                    if "Duplicate entry" in str(e):
                        logger.warning(f"Duplicate employee record: {employee.employee_id}")
                        raise HTTPException(
                            status_code=status.HTTP_409_CONFLICT,
                            detail=f"Employee record already exists: {employee.employee_id}"
                        )
                    else:
                        logger.error(f"Database error: {str(e)}")
                        raise HTTPException(
                            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                            detail="Database error"
                        )
    
    except Exception as e:
        if isinstance(e, HTTPException):
            raise
        logger.error(f"Failed to create employee record: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid employee data: {str(e)}"
        )

@app.post("/api/employees/bulk", status_code=status.HTTP_201_CREATED)
@log_execution_time
@error_handler
async def create_employees_bulk(employees: List[EmployeeCreate]):
    """Create multiple employee records in bulk."""
    if not employees:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No employee records provided"
        )
    
    async with get_db_connection() as conn:
        async with conn.cursor() as cursor:
            try:
                values = []
                for emp_data in employees:
                    # Convert to Employee object for validation
                    employee = Employee(
                        employee_id=emp_data.employee_id,
                        name=emp_data.name,
                        email=emp_data.email,
                        department=emp_data.department,
                        designation=emp_data.designation,
                        salary=emp_data.salary,
                        date_of_joining=emp_data.date_of_joining
                    )
                    values.append((
                        employee.employee_id,
                        employee.name,
                        employee.email,
                        employee.department,
                        employee.designation,
                        employee.salary,
                        employee.date_of_joining
                    ))
                
                await cursor.executemany("""
                    INSERT INTO employees 
                    (employee_id, name, email, department, designation, salary, date_of_joining)
                    VALUES (%s, %s, %s, %s, %s, %s, %s)
                    ON DUPLICATE KEY UPDATE
                    name=VALUES(name),
                    email=VALUES(email),
                    department=VALUES(department),
                    designation=VALUES(designation),
                    salary=VALUES(salary),
                    date_of_joining=VALUES(date_of_joining)
                """, values)
                
                await conn.commit()
                logger.info(f"Bulk insert completed: {len(employees)} records")
                return {"status": "success", "message": f"Created {len(employees)} employee records"}
            
            except Exception as e:
                await conn.rollback()
                logger.error(f"Bulk insert failed: {str(e)}")
                raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    detail=f"Bulk insert failed: {str(e)}"
                )

# Health check endpoint
@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy"}

if __name__ == "__main__":
    uvicorn.run("server:app", host="0.0.0.0", port=8000)
