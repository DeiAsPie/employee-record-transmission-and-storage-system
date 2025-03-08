# Employee Record Transmission and Storage System

A high-performance client-server application that processes employee records from CSV files and stores them in a MySQL database, utilizing Python advanced coding techniques like function decorators, data classes, and concurrency.

## Features

- **Asynchronous Processing**: Uses asyncio for non-blocking operations
- **Data Validation**: Validates employee data through data classes and decorators
- **High Performance**: Implements bulk inserts and connection pooling
- **Error Handling**: Comprehensive error handling and logging
- **Scalable Design**: Efficient architecture for handling large datasets

## Architecture

- **Client**: Reads CSV records and sends to server asynchronously
- **Server**: FastAPI application that receives, validates, and stores records
- **Database**: MySQL database for persistent storage

## Setup Instructions

### Prerequisites

- Python 3.8+ 
- MySQL Server
- pip (Python package manager)

### Database Setup

1. Install MySQL server if not already installed
2. Execute the database schema script:

```bash
mysql -u root -p < database/db_schema.sql
```

### Installation

1. Clone the repository:
```bash
git clone https://github.com/yourusername/employee-record-system.git
cd employee-record-system
```

2. Create and activate a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

### Configuration

1. Update database connection settings in `server/server.py` if needed.

### Running the Application

1. Start the server:
```bash
python server/server.py
```

2. Run the client (in a separate terminal):
```bash
python client/client.py
```

## Usage

1. Place your CSV file with employee records in the project directory
2. Update the CSV file path in `client/client.py` if needed
3. Run the client to process the file and send records to the server

## Advanced Features

- **Function Decorators**: Used for logging execution time, error handling, and input validation
- **Data Classes**: Represent employee records with validation
- **Concurrency**: Async/await patterns for efficient data processing
- **Bulk Operations**: Batch processing for better performance

## Testing

Run the tests with pytest:

```bash
pytest tests/
```

## License

MIT
