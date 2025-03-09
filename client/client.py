import os
import time
import logging
import asyncio
import functools
import json
import pandas as pd
import aiohttp
from dataclasses import dataclass
from datetime import datetime

# Configure logging
logging.basicConfig(level=logging.INFO,
                    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger("client")

# Configuration
SERVER_URL = os.getenv('SERVER_URL', 'http://server:8000')
CSV_FILE = os.getenv('CSV_FILE', '/app/data/sample_data.csv')
BATCH_SIZE = 10  # Number of concurrent requests
MAX_RETRIES = 3  # Max retries for failed requests

# Employee data class
@dataclass
class Employee:
    employee_id: str
    name: str
    email: str
    department: str
    designation: str
    salary: float
    date_of_joining: str

# Decorator for logging execution time
def log_execution_time(func):
    @functools.wraps(func)
    async def wrapper(*args, **kwargs):
        start_time = time.time()
        result = await func(*args, **kwargs)
        end_time = time.time()
        logger.info(f"{func.__name__} executed in {end_time - start_time:.4f} seconds")
        return result
    return wrapper

# Read CSV file
def read_csv(file_path):
    logger.info(f"Reading CSV file: {file_path}")
    try:
        df = pd.read_csv(file_path)
        employees = []
        for _, row in df.iterrows():
            employee = Employee(
                employee_id=row['employee_id'],
                name=row['name'],
                email=row['email'],
                department=row['department'],
                designation=row['designation'],
                salary=float(row['salary']),
                date_of_joining=row['date_of_joining']
            )
            employees.append(employee)
        logger.info(f"Successfully read {len(employees)} employee records")
        return employees
    except Exception as e:
        logger.error(f"Error reading CSV: {str(e)}")
        raise

# Retry decorator
def retry_on_failure(max_retries=MAX_RETRIES, delay=1):
    def decorator(func):
        @functools.wraps(func)
        async def wrapper(*args, **kwargs):
            for attempt in range(max_retries):
                try:
                    return await func(*args, **kwargs)
                except Exception as e:
                    if attempt < max_retries - 1:
                        logger.warning(f"Attempt {attempt + 1} failed, retrying in {delay}s: {str(e)}")
                        await asyncio.sleep(delay)
                    else:
                        logger.error(f"All {max_retries} attempts failed: {str(e)}")
                        raise
        return wrapper
    return decorator

# Send employee records to server
@retry_on_failure()
async def send_employee(session, employee):
    async with session.post(
        f"{SERVER_URL}/employee",
        json={
            "employee_id": employee.employee_id,
            "name": employee.name,
            "email": employee.email,
            "department": employee.department,
            "designation": employee.designation,
            "salary": employee.salary,
            "date_of_joining": employee.date_of_joining
        }
    ) as response:
        if response.status != 200:
            error_text = await response.text()
            logger.error(f"Error sending employee {employee.employee_id}: {response.status}, {error_text}")
            raise Exception(f"Error sending employee: {response.status}, {error_text}")
        result = await response.json()
        logger.debug(f"Employee {employee.employee_id} sent successfully")
        return result

# Process batch
async def trigger_batch_processing(session):
    async with session.post(f"{SERVER_URL}/process-batch") as response:
        if response.status != 200:
            error_text = await response.text()
            logger.error(f"Error triggering batch processing: {response.status}, {error_text}")
        else:
            result = await response.json()
            logger.info("Batch processing triggered")

# Main function
@log_execution_time
async def main():
    # Wait for server to be ready
    logger.info("Waiting for server to be ready...")
    await asyncio.sleep(10)
    
    # Read employees from CSV
    employees = read_csv(CSV_FILE)
    
    # Create session
    async with aiohttp.ClientSession() as session:
        # Check server health
        try:
            async with session.get(f"{SERVER_URL}/health") as response:
                if response.status != 200:
                    logger.error("Server is not healthy, exiting")
                    return
                logger.info("Server is healthy, proceeding with data transmission")
        except Exception as e:
            logger.error(f"Error connecting to server: {str(e)}")
            return
        
        # Process employees in batches for concurrent processing
        total_employees = len(employees)
        logger.info(f"Starting to process {total_employees} employees")
        
        for i in range(0, total_employees, BATCH_SIZE):
            batch = employees[i:i+BATCH_SIZE]
            tasks = [send_employee(session, employee) for employee in batch]
            results = await asyncio.gather(*tasks, return_exceptions=True)
            
            # Log any exceptions
            for j, result in enumerate(results):
                if isinstance(result, Exception):
                    logger.error(f"Failed to process employee {batch[j].employee_id}: {str(result)}")
            
            logger.info(f"Processed batch {i//BATCH_SIZE + 1}/{(total_employees + BATCH_SIZE - 1)//BATCH_SIZE}")
        
        # Ensure final batch is processed
        await trigger_batch_processing(session)
        
        logger.info("All employees processed successfully")

if __name__ == "__main__":
    asyncio.run(main())
