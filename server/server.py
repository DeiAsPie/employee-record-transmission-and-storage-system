import os
import time
import logging
import asyncio
import functools
from typing import List, Optional
from dataclasses import dataclass
from datetime import datetime
import aiomysql
from fastapi import FastAPI, HTTPException, UploadFile, File, Form, APIRouter
from pydantic import BaseModel, EmailStr, validator
import csv
import tempfile
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

# Configure logging
logging.basicConfig(level=logging.INFO,
                    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger("server")

# Employee data class
@dataclass
class Employee:
    employee_id: str
    name: str
    email: str
    department: str
    designation: str
    salary: float
    date_of_joining: datetime

# Pydantic model for validation
class EmployeeModel(BaseModel):
    employee_id: str
    name: str
    email: EmailStr
    department: str
    designation: str
    salary: float
    date_of_joining: str

    @validator('employee_id')
    def employee_id_must_be_valid(cls, v):
        # More flexible validator: accept any non-empty string
        # Can be numeric (from CSV) or prefixed with EMP (from direct API calls)
        if not v or not str(v).strip():
            raise ValueError('employee_id must not be empty')
        return str(v).strip()  # Convert to string and clean whitespace
    
    @validator('salary')
    def salary_must_be_positive(cls, v):
        if v <= 0:
            raise ValueError('salary must be positive')
        return v
    
    @validator('date_of_joining')
    def date_of_joining_must_be_valid(cls, v):
        try:
            datetime.strptime(v, '%Y-%m-%d')
            return v
        except ValueError:
            raise ValueError('date_of_joining must be in YYYY-MM-DD format')

# Function decorators
def log_execution_time(func):
    @functools.wraps(func)
    async def wrapper(*args, **kwargs):
        start_time = time.time()
        result = await func(*args, **kwargs)
        end_time = time.time()
        logger.info(f"{func.__name__} executed in {end_time - start_time:.4f} seconds")
        return result
    return wrapper

def validate_input(func):
    @functools.wraps(func)
    async def wrapper(employee: EmployeeModel):
        logger.info(f"Validating employee: {employee.employee_id}")
        # Validation is handled by Pydantic
        return await func(employee)
    return wrapper

def handle_errors(func):
    @functools.wraps(func)
    async def wrapper(*args, **kwargs):
        try:
            return await func(*args, **kwargs)
        except Exception as e:
            logger.error(f"Error in {func.__name__}: {str(e)}")
            raise HTTPException(status_code=500, detail=str(e))
    return wrapper

# Database connection pool with retry logic
async def create_db_pool(max_retries=10, retry_delay=2):
    """Create a database connection pool with retry logic"""
    retries = 0
    last_exception = None
    
    while retries < max_retries:
        try:
            logger.info(f"Attempting to connect to database (attempt {retries+1}/{max_retries})...")
            pool = await aiomysql.create_pool(
                host=os.getenv("DB_HOST", "db"),
                port=int(os.getenv("DB_PORT", "3306")),
                user=os.getenv("DB_USER", "employee_user"),
                password=os.getenv("DB_PASSWORD", "employee_password"),
                db=os.getenv("DB_NAME", "employee_db"),
                autocommit=True
            )
            logger.info("Successfully connected to the database")
            return pool
        except Exception as e:
            last_exception = e
            retries += 1
            logger.warning(f"Failed to connect to the database: {str(e)}. Retrying in {retry_delay} seconds...")
            await asyncio.sleep(retry_delay)
    
    # If we've exhausted all retries, raise the last exception
    logger.error(f"Failed to connect to the database after {max_retries} attempts")
    raise last_exception

# FastAPI setup
app = FastAPI(title="Employee Record API")
db_pool = None

# Create an APIRouter for all API endpoints
api_router = APIRouter(prefix="/api")

# Mount static files for frontend
frontend_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "frontend"))
if os.path.exists(frontend_dir):
    app.mount("/static", StaticFiles(directory=frontend_dir), name="static")
else:
    # Create the directory if it doesn't exist
    os.makedirs(frontend_dir, exist_ok=True)
    logger.warning(f"Created empty frontend directory at {frontend_dir}")
    app.mount("/static", StaticFiles(directory=frontend_dir), name="static")

@app.on_event("startup")
async def startup():
    global db_pool
    db_pool = await create_db_pool()
    logger.info("Database connection pool created")

@app.on_event("shutdown")
async def shutdown():
    global db_pool
    if db_pool:
        db_pool.close()
        await db_pool.wait_closed()
        logger.info("Database connection pool closed")

# Batch processing support
employee_batch = []
batch_size = 50
batch_lock = asyncio.Lock()

def format_sql_value(value):
    """Format a value for safe SQL insertion"""
    if isinstance(value, datetime):
        return value.strftime('%Y-%m-%d')
    elif value is None:
        return None
    return str(value)

async def process_batch():
    global employee_batch
    if not employee_batch:
        return
    
    successful_records = 0
    failed_records = 0
    
    async with db_pool.acquire() as conn:
        async with conn.cursor() as cursor:
            # Process each record individually for better error isolation
            for emp in employee_batch[:]:
                try:
                    # Convert datetime to string in YYYY-MM-DD format for MySQL
                    date_str = format_sql_value(emp.date_of_joining)
                    
                    query = """
                    INSERT INTO employees (employee_id, name, email, department, designation, salary, date_of_joining) 
                    VALUES (%s, %s, %s, %s, %s, %s, %s)
                    ON DUPLICATE KEY UPDATE 
                    name=%s, email=%s, department=%s, designation=%s, salary=%s, date_of_joining=%s
                    """
                    
                    values = (
                        emp.employee_id, emp.name, emp.email, emp.department, emp.designation, emp.salary, date_str,
                        emp.name, emp.email, emp.department, emp.designation, emp.salary, date_str
                    )
                    
                    # Log the actual values for debugging
                    logger.info(f"Processing record: {values}")
                    
                    await cursor.execute(query, values)
                    # Explicitly commit after each record for extra safety
                    # This might be redundant with autocommit=True but ensures the change is saved
                    await conn.commit()
                    successful_records += 1
                except Exception as e:
                    failed_records += 1
                    logger.error(f"Error processing record {emp.employee_id}: {str(e)}")
                    logger.error(f"Problematic record data: {emp.__dict__}")
                    logger.error(f"SQL query: {query}")
            
            logger.info(f"Batch result: {successful_records} successful, {failed_records} failed")
            employee_batch = []

@api_router.post("/employee")
@handle_errors
@validate_input
@log_execution_time
async def add_employee(employee: EmployeeModel):
    global employee_batch
    
    # Standardize employee_id format (prepend EMP if numeric)
    emp_id = employee.employee_id
    if emp_id.isdigit():
        emp_id = f"EMP{emp_id}"
    
    emp = Employee(
        employee_id=emp_id,
        name=employee.name,
        email=employee.email,
        department=employee.department,
        designation=employee.designation,
        salary=employee.salary,
        date_of_joining=datetime.strptime(employee.date_of_joining, '%Y-%m-%d')
    )
    
    async with batch_lock:
        employee_batch.append(emp)
        # Process batch immediately instead of waiting for batch_size
        await process_batch()
    
    return {"status": "success", "message": f"Employee {employee.employee_id} added/updated"}

@api_router.post("/process-batch")
@handle_errors
@log_execution_time
async def trigger_batch_processing():
    async with batch_lock:
        try:
            await process_batch()
            return {"status": "success", "message": "Batch processing completed"}
        except Exception as e:
            logger.error(f"Error in batch processing: {str(e)}")
            raise HTTPException(status_code=500, detail=f"Batch processing failed: {str(e)}")

@api_router.get("/health")
async def health_check():
    return {"status": "healthy"}

# Root route to serve the frontend index page
@app.get("/")
async def frontend_index():
    """Serve the frontend index page"""
    index_path = os.path.join(frontend_dir, "index.html")
    if os.path.exists(index_path):
        return FileResponse(index_path)
    else:
        raise HTTPException(status_code=404, detail="Frontend not available")

@api_router.post("/upload-csv")
@handle_errors
@log_execution_time
async def upload_csv(file: UploadFile = File(...)):
    """
    Upload and process a CSV file with employee records
    """
    if not file.filename.endswith('.csv'):
        raise HTTPException(status_code=400, detail="Only CSV files are allowed")
    
    logger.info(f"Received CSV upload: {file.filename}")
    
    # Create a temporary file to store the uploaded content
    with tempfile.NamedTemporaryFile(delete=False, suffix='.csv') as temp_file:
        content = await file.read()
        temp_file.write(content)
        temp_path = temp_file.name
    
    try:
        # Process the CSV file
        with open(temp_path, 'r', encoding='utf-8') as csv_file:
            csv_reader = csv.DictReader(csv_file)
            
            total_records = 0
            processed_records = 0
            failed_records = 0
            
            for row in csv_reader:
                total_records += 1
                
                try:
                    # Convert the CSV row to an EmployeeModel
                    employee = EmployeeModel(
                        employee_id=row['employee_id'],
                        name=row['name'],
                        email=row['email'],
                        department=row['department'],
                        designation=row['designation'],
                        salary=float(row['salary']),
                        date_of_joining=row['date_of_joining']
                    )
                    
                    # Add the employee using the existing endpoint logic
                    emp_id = employee.employee_id
                    if emp_id.isdigit():
                        emp_id = f"EMP{emp_id}"
                    
                    emp = Employee(
                        employee_id=emp_id,
                        name=employee.name,
                        email=employee.email,
                        department=employee.department,
                        designation=employee.designation,
                        salary=employee.salary,
                        date_of_joining=datetime.strptime(employee.date_of_joining, '%Y-%m-%d')
                    )
                    
                    async with batch_lock:
                        employee_batch.append(emp)
                    
                    processed_records += 1
                    
                except Exception as e:
                    failed_records += 1
                    logger.error(f"Error processing row {total_records}: {str(e)}")
                    logger.error(f"Problematic row: {row}")
            
            # Process the batch after all records are loaded
            if employee_batch:
                async with batch_lock:
                    await process_batch()
            
            return {
                "status": "success",
                "message": f"CSV processed: {processed_records} records added, {failed_records} failed",
                "total": total_records,
                "successful": processed_records,
                "failed": failed_records
            }
    
    except Exception as e:
        logger.error(f"Error processing CSV: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error processing CSV: {str(e)}")
    
    finally:
        # Clean up the temporary file
        if os.path.exists(temp_path):
            os.unlink(temp_path)

@api_router.get("/employees")
@handle_errors
@log_execution_time
async def get_employees():
    """Get all employees from the database"""
    logger.info("Fetching employees from database")
    try:
        async with db_pool.acquire() as conn:
            async with conn.cursor(aiomysql.DictCursor) as cursor:
                # First check if employees table exists
                await cursor.execute("""
                    SELECT COUNT(*) as table_exists 
                    FROM information_schema.tables 
                    WHERE table_schema = %s 
                    AND table_name = 'employees'
                """, (os.getenv("DB_NAME", "employee_db"),))
                
                table_check = await cursor.fetchone()
                if not table_check or table_check['table_exists'] == 0:
                    logger.warning("Employees table doesn't exist yet")
                    return {"employees": []}
                
                # Now check if the table has records
                await cursor.execute("SELECT COUNT(*) as count FROM employees")
                count_result = await cursor.fetchone()
                record_count = count_result['count']
                logger.info(f"Found {record_count} employee records in the database")
                
                if record_count == 0:
                    logger.warning("No employees found in the database")
                    return {"employees": []}
                
                # Fetch all employees
                logger.info("Executing query to fetch all employees")
                await cursor.execute("SELECT * FROM employees ORDER BY date_of_joining DESC")
                employees = await cursor.fetchall()
                
                # Convert objects to serializable format
                serializable_employees = []
                for emp in employees:
                    serializable_emp = dict(emp)
                    # Convert date objects to string for JSON serialization
                    if isinstance(serializable_emp['date_of_joining'], datetime):
                        serializable_emp['date_of_joining'] = serializable_emp['date_of_joining'].isoformat()
                    serializable_employees.append(serializable_emp)
                
                logger.info(f"Successfully fetched {len(serializable_employees)} employees")
                return {"employees": serializable_employees}
    except Exception as e:
        logger.error(f"Error fetching employees: {str(e)}")
        import traceback
        logger.error(f"Traceback: {traceback.format_exc()}")
        raise HTTPException(status_code=500, detail=f"Database error: {str(e)}")

@app.get("/employees")
async def employees_page():
    """Serve the employees page"""
    employees_path = os.path.join(frontend_dir, "employees.html")
    if os.path.exists(employees_path):
        return FileResponse(employees_path)
    else:
        raise HTTPException(status_code=404, detail="Employees page not available")

# Include the router in the main app
app.include_router(api_router)

@app.get("/health")
async def health_check():
    return {"status": "healthy"}
