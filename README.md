# Software Modernization API Backend

A FastAPI-based backend service for managing software modernization tasks with JSON file storage.

## Features

- 🚀 **FastAPI Framework**: High-performance, modern Python web framework
- 📝 **Task Management**: CRUD operations for software modernization tasks
- 💾 **JSON Storage**: Simple file-based data persistence
- 🔄 **CORS Support**: Ready for React frontend integration
- 📚 **Auto Documentation**: Interactive API docs with Swagger UI
- ✅ **Data Validation**: Pydantic models for request/response validation
- 🕒 **Task Scheduling**: Support for date/time based task organization
- 🔍 **Task Filtering**: Get past, upcoming, or all tasks

## Project Structure

```
backend/
├── data/                      # JSON data storage
│   └── tasks.json            # Task data file (auto-created)
├── models/
│   ├── __init__.py
│   └── task.py               # Pydantic models
├── routers/
│   ├── __init__.py
│   └── tasks.py              # Task endpoints
├── services/
│   ├── __init__.py
│   └── task_service.py       # Business logic
├── main.py                   # FastAPI application
├── run.py                    # Server run script
├── requirements.txt          # Python dependencies
└── README.md                # This file
```

## Installation

### Prerequisites

- Python 3.8 or higher
- pip (Python package installer)

### Setup

1. **Navigate to the backend directory**:
   ```bash
   cd backend
   ```

2. **Create a virtual environment** (recommended):
   ```bash
   python -m venv venv
   
   # Windows
   venv\Scripts\activate
   
   # macOS/Linux
   source venv/bin/activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

## Running the Server

### Option 1: Using the run script (recommended)
```bash
python run.py
```

### Option 2: Direct uvicorn command
```bash
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

### Option 3: Using main.py
```bash
python main.py
```

### Command Line Options

The `run.py` script supports several options:

```bash
python run.py --help
python run.py --host 127.0.0.1 --port 8080 --reload --log-level debug
```

Options:
- `--host`: Host to bind to (default: 0.0.0.0)
- `--port`: Port to bind to (default: 8000)
- `--reload`: Enable auto-reload for development
- `--log-level`: Set log level (debug, info, warning, error)

## API Endpoints

Once the server is running, you can access:

- **API Base URL**: `http://localhost:8000`
- **Interactive Docs**: `http://localhost:8000/docs`
- **ReDoc**: `http://localhost:8000/redoc`
- **Health Check**: `http://localhost:8000/health`

### Task Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/api/tasks/` | Create a new task |
| `GET` | `/api/tasks/` | Get all tasks |
| `GET` | `/api/tasks/{task_id}` | Get a specific task |
| `PUT` | `/api/tasks/{task_id}` | Update a task |
| `DELETE` | `/api/tasks/{task_id}` | Delete a task |
| `GET` | `/api/tasks/upcoming` | Get upcoming tasks |
| `GET` | `/api/tasks/past` | Get past tasks |
| `GET` | `/api/tasks/count` | Get task count |

### Example API Usage

#### Create a Task
```bash
curl -X POST "http://localhost:8000/api/tasks/" \
     -H "Content-Type: application/json" \
     -d '{
       "taskName": "Migrate legacy database",
       "details": "Migrate from Oracle 11g to PostgreSQL 14",
       "date": "2024-12-25",
       "time": "14:30"
     }'
```

#### Get All Tasks
```bash
curl -X GET "http://localhost:8000/api/tasks/"
```

#### Get a Specific Task
```bash
curl -X GET "http://localhost:8000/api/tasks/task_12345"
```

#### Update a Task
```bash
curl -X PUT "http://localhost:8000/api/tasks/task_12345" \
     -H "Content-Type: application/json" \
     -d '{
       "taskName": "Updated task name",
       "details": "Updated details"
     }'
```

#### Delete a Task
```bash
curl -X DELETE "http://localhost:8000/api/tasks/task_12345"
```

## Data Models

### TaskCreate
```json
{
  "taskName": "string (1-200 chars)",
  "details": "string (1-1000 chars)", 
  "date": "YYYY-MM-DD",
  "time": "HH:MM"
}
```

### TaskResponse
```json
{
  "id": "string",
  "taskName": "string",
  "details": "string",
  "date": "YYYY-MM-DD", 
  "time": "HH:MM",
  "createdAt": "ISO datetime"
}
```

## Data Storage

Tasks are stored in `backend/data/tasks.json` with the following structure:

```json
{
  "tasks": [
    {
      "id": "task_12345",
      "taskName": "Migrate legacy database",
      "details": "Migrate from Oracle 11g to PostgreSQL 14",
      "date": "2024-12-25",
      "time": "14:30",
      "createdAt": "2024-01-15T10:30:00"
    }
  ],
  "metadata": {
    "created_at": "2024-01-15T09:00:00",
    "last_updated": "2024-01-15T10:30:00",
    "version": "1.0"
  }
}
```

## Frontend Integration

This backend is designed to work with the React Software Modernization frontend. The CORS configuration allows requests from:

- `http://localhost:3000` (React development server)
- `http://127.0.0.1:3000`
- `http://localhost:3001`
- `http://127.0.0.1:3001`

## Development

### Adding New Endpoints

1. Add new endpoint functions to `routers/tasks.py`
2. Create new Pydantic models in `models/task.py` if needed
3. Add business logic to `services/task_service.py`

### Testing the API

Use the interactive documentation at `http://localhost:8000/docs` to test endpoints directly in the browser.

## Error Handling

The API includes comprehensive error handling:

- **400 Bad Request**: Invalid input data
- **404 Not Found**: Task not found
- **422 Unprocessable Entity**: Validation errors
- **500 Internal Server Error**: Server errors

## Logging

The server logs all requests and includes timestamps. Use `--log-level debug` for detailed logging during development.

## Production Considerations

For production deployment:

1. **Use a proper database** instead of JSON files
2. **Add authentication/authorization**
3. **Implement rate limiting**
4. **Add input sanitization**
5. **Use environment variables** for configuration
6. **Add comprehensive monitoring**
7. **Use HTTPS**

## Troubleshooting

### Common Issues

1. **Port already in use**: Change the port using `--port 8080`
2. **Permission denied**: Check file permissions for the data directory
3. **Module not found**: Ensure you're in the backend directory and dependencies are installed

### Debug Mode

Run with debug logging to see detailed information:
```bash
python run.py --reload --log-level debug
```

## Contributing

1. Follow PEP 8 style guidelines
2. Add type hints to all functions
3. Update documentation for new features
4. Test endpoints using the interactive docs

## License

This project is part of the Software Modernization suite and follows the same license terms. 