# Employee Record Management System

This project implements a web-based application that processes employee records from CSV files and stores them in a MySQL database, using FastAPI backend and a responsive frontend.

## Features

- Web interface for CSV upload and employee data management
- FastAPI backend with proper validation and error handling
- Real-time employee data viewing with search and filtering capabilities
- Responsive design that works on various devices
- Secure data storage in MySQL database
- Error handling and data validation on both frontend and backend
- Containerized with Docker for easy deployment

## Demo
![Employee Management System Demo](demo.gif)

The demo shows how to:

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
2. Build and start the server container that serves both the API and frontend

Once running, access the application at: http://localhost:8000

## System Components

- **Frontend**: HTML/CSS/JS web interface for CSV uploads and data viewing
- **Backend API**: FastAPI application that validates and processes data
- **Database**: MySQL database for storing employee records

## Project Structure

```
.
├── frontend/             # Frontend application
│   ├── index.html        # Main HTML file
│   ├── styles.css        # CSS styles
│   ├── scripts.js        # JavaScript code
│   └── Dockerfile        # Frontend container definition
├── backend/              # Backend application
│   ├── main.py           # FastAPI application code
│   ├── Dockerfile        # Backend container definition
│   └── requirements.txt  # Backend dependencies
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
