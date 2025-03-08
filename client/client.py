import asyncio
import csv
import logging
import sys
from datetime import datetime
from pathlib import Path
import aiohttp
import json
from typing import List, Dict, Any
import time
import random
from concurrent.futures import ThreadPoolExecutor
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

# Get configuration from environment variables
SERVER_HOST = os.environ.get('SERVER_HOST', 'localhost')
SERVER_PORT = os.environ.get('SERVER_PORT', '8000')
CSV_FILE_PATH = os.environ.get('CSV_FILE_PATH', 'sample_data.csv')

class EmployeeClient:
    def __init__(self, server_url: str, csv_file_path: str, batch_size: int = 50):
        """
        Initialize the client with server URL and CSV file path
        
        Args:
            server_url: URL of the server API endpoint
            csv_file_path: Path to the CSV file containing employee records
            batch_size: Number of records to send in a batch
        """
        self.server_url = server_url
        self.csv_file_path = csv_file_path
        self.batch_size = batch_size
    
    async def read_csv_file(self) -> List[Dict[str, Any]]:
        """Read employee records from CSV file."""
        records = []
        
        with open(self.csv_file_path, 'r', newline='') as csvfile:
            reader = csv.DictReader(csvfile)
            for row in reader:
                # Convert salary to float if it exists
                if 'salary' in row:
                    try:
                        row['salary'] = float(row['salary'])
                    except ValueError:
                        logger.error(f"Invalid salary value: {row['salary']}")
                        continue
                
                # Parse date_of_joining if exists
                if 'date_of_joining' in row:
                    try:
                        # Try different date formats
                        formats = ['%Y-%m-%d', '%d/%m/%Y', '%m/%d/%Y']
                        for fmt in formats:
                            try:
                                row['date_of_joining'] = datetime.strptime(row['date_of_joining'], fmt)
                                break
                            except ValueError:
                                continue
                        else:
                            # If none of the formats work
                            raise ValueError(f"Unrecognized date format: {row['date_of_joining']}")
                    except Exception as e:
                        logger.error(f"Date parsing error: {str(e)}")
                        continue
                
                records.append(row)
        
        logger.info(f"Read {len(records)} records from CSV")
        return records
    
    @log_execution_time
    @error_handler
    async def send_record(self, session: aiohttp.ClientSession, record: Dict[str, Any]) -> None:
        """Send a single employee record to the server."""
        try:
            # Create Employee object to validate data
            employee = Employee(**record)
            async with session.post(
                self.server_url,
                json=employee.to_dict(),
                headers={'Content-Type': 'application/json'}
            ) as response:
                if response.status != 201:
                    response_text = await response.text()
                    logger.error(f"Failed to send record {record.get('employee_id')}: {response.status} - {response_text}")
                else:
                    logger.debug(f"Successfully sent record {record.get('employee_id')}")
        except Exception as e:
            logger.error(f"Error processing record {record.get('employee_id', 'unknown')}: {str(e)}")
            raise
    
    async def send_records_batch(self, session: aiohttp.ClientSession, batch: List[Dict[str, Any]]) -> None:
        """Send a batch of records concurrently."""
        tasks = []
        for record in batch:
            # Add a small random delay to avoid overwhelming the server
            await asyncio.sleep(random.uniform(0.01, 0.1))
            task = asyncio.create_task(self.send_record(session, record))
            tasks.append(task)
        
        await asyncio.gather(*tasks, return_exceptions=True)
    
    @log_execution_time
    async def run(self) -> None:
        """Main client function to read CSV and send records to server."""
        try:
            # Read all records from CSV
            records = await self.read_csv_file()
            
            # Create batches of records
            batches = [records[i:i+self.batch_size] for i in range(0, len(records), self.batch_size)]
            
            async with aiohttp.ClientSession() as session:
                start_time = time.time()
                
                # Process batches sequentially to avoid overwhelming the server
                for i, batch in enumerate(batches):
                    logger.info(f"Processing batch {i+1}/{len(batches)} ({len(batch)} records)")
                    await self.send_records_batch(session, batch)
                
                end_time = time.time()
                logger.info(f"All records processed in {end_time - start_time:.2f} seconds")
        
        except Exception as e:
            logger.error(f"Client execution failed: {str(e)}")
            raise

async def main():
    # Configuration from environment variables
    server_url = f"http://{SERVER_HOST}:{SERVER_PORT}/api/employees"
    csv_file_path = CSV_FILE_PATH
    
    logger.info(f"Starting client with server URL: {server_url}")
    logger.info(f"Using CSV file: {csv_file_path}")
    
    client = EmployeeClient(server_url, csv_file_path)
    await client.run()

if __name__ == "__main__":
    asyncio.run(main())
