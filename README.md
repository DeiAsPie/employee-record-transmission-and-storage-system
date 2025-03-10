# Employee Record Transmission and Storage System

This project implements a client-server application that processes employee records from a CSV file and stores them in a MySQL database using advanced Python techniques.

## Features

- Client reads CSV file and sends records to the server
- Server validates incoming data and stores them in MySQL
- Uses function decorators for logging, validation, and error handling
- Implements data classes for structured data representation
- Utilizes async programming for better performance
- Bulk inserts for optimized database operations
- Error handling and retries for fault tolerance
- Containerized with Docker for easy deployment

## Demo

![Employee Management System Demo](demo.mp4)


Click the image above to watch a demonstration of the Employee Record Transmission and Storage System in action. The demo shows how to:

1. Upload employee records using the CSV uploader
2. View and search employee records in the database
3. Filter employees by department
4. Handle error cases and validation

## Prerequisites

- Docker and Docker Compose installed on your system

## Running the Project

To run the entire system with a single command:

```bash
docker-compose up
```

This will:
1. Start a MySQL database container
2. Build and start the server container
3. Build and start the client container that reads CSV and sends data

## System Components

- **Client**: Reads employee records from CSV, sends them to the server
- **Server**: REST API that validates and stores employee records
- **Database**: MySQL database for storing employee records

## Project Structure

```
.
├── client/               # Client application
│   ├── client.py         # Client code
│   ├── Dockerfile        # Client container definition
│   └── requirements.txt  # Client dependencies
├── server/               # Server application
│   ├── server.py         # Server code
│   ├── Dockerfile        # Server container definition
│   └── requirements.txt  # Server dependencies
├── db/                   # Database scripts
│   └── init.sql          # Database initialization
├── sample_data.csv       # Sample employee records
├── docker-compose.yml    # Docker compose definition
└── README.md             # Project documentation
```

## Advanced Python Features Used

1. **Function Decorators**:
   - `@log_execution_time` - Logs execution time of functions
   - `@validate_input` - Validates incoming data
   - `@handle_errors` - Centralizes error handling
   - `@retry_on_failure` - Implements retry logic

2. **Data Classes**:
   - `Employee` data class with type hints

3. **Async Programming**:
   - `async/await` for non-blocking I/O operations
   - Concurrent processing with `asyncio.gather`

4. **Pydantic for Validation**:
   - Data validation using Pydantic models

## Monitoring and Troubleshooting

To view logs:
```bash
docker-compose logs -f
```

To check if everything is running:
```bash
docker-compose ps
```
