# Design Document - FastAPI Todo List

## Overview

This design describes a RESTful API built with FastAPI for managing todo items. The application follows a layered architecture with clear separation between API endpoints, business logic, and data storage. The implementation uses in-memory storage for simplicity and focuses on core CRUD operations with proper HTTP semantics.

## Architecture

The application follows a three-layer architecture:

1. **API Layer**: FastAPI route handlers that process HTTP requests and responses
2. **Service Layer**: Business logic for todo operations
3. **Data Layer**: In-memory storage for todo items

```
Client → FastAPI Routes → Service Logic → In-Memory Store
```

## Components and Interfaces

### TodoItem Model

The core data model representing a todo item:

```python
class TodoItem(BaseModel):
    id: int
    title: str
    description: Optional[str] = None
    completed: bool = False
```

### TodoCreate Model

Input model for creating new todos (excludes id and completed):

```python
class TodoCreate(BaseModel):
    title: str
    description: Optional[str] = None
```

### TodoUpdate Model

Input model for updating todos (all fields optional):

```python
class TodoUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    completed: Optional[bool] = None
```

### API Endpoints

| Method | Endpoint | Description | Request Body | Response |
|--------|----------|-------------|--------------|----------|
| POST | /todos | Create a new todo | TodoCreate | TodoItem (201) |
| GET | /todos | Get all todos | None | List[TodoItem] (200) |
| GET | /todos/{id} | Get a specific todo | None | TodoItem (200) or 404 |
| PUT | /todos/{id} | Update a todo | TodoUpdate | TodoItem (200) or 404 |
| DELETE | /todos/{id} | Delete a todo | None | 204 or 404 |

### In-Memory Storage

A simple dictionary-based storage mechanism:

```python
todos_db: Dict[int, TodoItem] = {}
todo_id_counter: int = 1
```

## Data Models

### TodoItem
- **id**: Unique integer identifier (auto-generated)
- **title**: Required string, the main task description
- **description**: Optional string, additional details about the task
- **completed**: Boolean flag indicating completion status (default: false)

### Validation Rules
- Title must not be empty
- ID is auto-generated and immutable
- Completed defaults to false on creation

## Error Handling

### HTTP Status Codes

- **200 OK**: Successful GET or PUT operation
- **201 Created**: Successful POST operation
- **204 No Content**: Successful DELETE operation
- **404 Not Found**: Todo item with specified ID does not exist
- **422 Unprocessable Entity**: Invalid request data (handled automatically by FastAPI)

### Error Response Format

FastAPI automatically provides detailed error responses for validation errors. For 404 errors, we'll use HTTPException:

```python
raise HTTPException(status_code=404, detail="Todo not found")
```

## Testing Strategy

### Unit Tests
- Test each CRUD operation independently
- Verify correct status codes are returned
- Test validation rules (empty title, invalid data)
- Test edge cases (non-existent IDs, empty list)

### Integration Tests
- Test complete workflows (create → read → update → delete)
- Verify data persistence across operations
- Test API documentation endpoints (/docs, /redoc)

### Test Framework
- Use pytest with FastAPI's TestClient
- Use in-memory storage (no external dependencies needed)
- Reset storage state between tests

## Implementation Notes

### FastAPI Features Used
- Pydantic models for request/response validation
- Automatic OpenAPI documentation generation
- Path parameters for resource identification
- HTTP exception handling
- Type hints for better IDE support

### Simplifications
- In-memory storage (data lost on restart)
- No authentication or authorization
- No pagination for list endpoint
- Single-user system (no user isolation)

### Future Enhancements (Out of Scope)
- Persistent database (SQLite, PostgreSQL)
- User authentication and multi-user support
- Filtering and sorting capabilities
- Due dates and priority levels
- Task categories or tags
