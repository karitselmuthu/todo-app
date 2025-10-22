"""
Comprehensive test suite for FastAPI Todo List API
Tests all CRUD operations and validation requirements
"""
import pytest
from fastapi.testclient import TestClient
from main import app, todos_db, todo_id_counter


@pytest.fixture
def client():
    """Create a TestClient instance for testing"""
    return TestClient(app)


@pytest.fixture(autouse=True)
def reset_database():
    """Reset the in-memory database before each test"""
    global todos_db
    todos_db.clear()
    # Reset the counter
    import main
    main.todo_id_counter = 1
    yield
    # Cleanup after test
    todos_db.clear()
    main.todo_id_counter = 1



# Tests for POST endpoint (Requirements: 1.1, 1.2, 1.3, 1.4)

def test_create_todo_with_title_and_description(client):
    """
    Requirement 1.1: WHEN the Client sends a POST request with title and optional description,
    THE TodoAPI SHALL create a new TodoItem with a unique identifier and return HTTP status 201
    """
    response = client.post("/todos", json={
        "title": "Buy groceries",
        "description": "Milk, eggs, bread"
    })
    
    assert response.status_code == 201
    data = response.json()
    assert data["id"] == 1
    assert data["title"] == "Buy groceries"
    assert data["description"] == "Milk, eggs, bread"


def test_create_todo_generates_unique_id(client):
    """
    Requirement 1.2: THE TodoAPI SHALL assign a unique integer identifier 
    to each newly created TodoItem
    """
    response1 = client.post("/todos", json={"title": "First task"})
    response2 = client.post("/todos", json={"title": "Second task"})
    
    assert response1.status_code == 201
    assert response2.status_code == 201
    
    id1 = response1.json()["id"]
    id2 = response2.json()["id"]
    
    assert id1 != id2
    assert isinstance(id1, int)
    assert isinstance(id2, int)


def test_create_todo_default_completed_status(client):
    """
    Requirement 1.3: THE TodoAPI SHALL set the completion status of newly created 
    TodoItem records to false by default
    """
    response = client.post("/todos", json={"title": "Test task"})
    
    assert response.status_code == 201
    data = response.json()
    assert data["completed"] is False


def test_create_todo_without_title_returns_422(client):
    """
    Requirement 1.4: IF the Client sends a POST request without a title field,
    THEN THE TodoAPI SHALL return HTTP status 422 with validation error details
    """
    response = client.post("/todos", json={"description": "No title"})
    
    assert response.status_code == 422
    error_data = response.json()
    assert "detail" in error_data


def test_create_todo_with_only_title(client):
    """Test creating a todo with only title (description is optional)"""
    response = client.post("/todos", json={"title": "Simple task"})
    
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "Simple task"
    assert data["description"] is None
    assert data["completed"] is False



# Tests for GET endpoints (Requirements: 2.1, 2.2, 2.3, 3.1, 3.2)

def test_get_all_todos_empty_list(client):
    """
    Requirement 2.2: THE TodoAPI SHALL return an empty array when the TodoStore 
    contains no TodoItem records
    """
    response = client.get("/todos")
    
    assert response.status_code == 200
    assert response.json() == []


def test_get_all_todos_returns_all_items(client):
    """
    Requirement 2.1: WHEN the Client sends a GET request to the todos endpoint,
    THE TodoAPI SHALL return all TodoItem records with HTTP status 200
    """
    # Create multiple todos
    client.post("/todos", json={"title": "Task 1", "description": "First"})
    client.post("/todos", json={"title": "Task 2", "description": "Second"})
    client.post("/todos", json={"title": "Task 3"})
    
    response = client.get("/todos")
    
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 3
    assert data[0]["title"] == "Task 1"
    assert data[1]["title"] == "Task 2"
    assert data[2]["title"] == "Task 3"


def test_get_all_todos_includes_all_properties(client):
    """
    Requirement 2.3: THE TodoAPI SHALL include all TodoItem properties in the response
    including id, title, description, and completion status
    """
    client.post("/todos", json={"title": "Complete task", "description": "Test desc"})
    
    response = client.get("/todos")
    
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    
    todo = data[0]
    assert "id" in todo
    assert "title" in todo
    assert "description" in todo
    assert "completed" in todo
    assert todo["title"] == "Complete task"
    assert todo["description"] == "Test desc"
    assert todo["completed"] is False


def test_get_todo_by_id_success(client):
    """
    Requirement 3.1: WHEN the Client sends a GET request with a valid TodoItem identifier,
    THE TodoAPI SHALL return the matching TodoItem with HTTP status 200
    """
    create_response = client.post("/todos", json={
        "title": "Specific task",
        "description": "Find me"
    })
    todo_id = create_response.json()["id"]
    
    response = client.get(f"/todos/{todo_id}")
    
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == todo_id
    assert data["title"] == "Specific task"
    assert data["description"] == "Find me"


def test_get_todo_by_id_not_found(client):
    """
    Requirement 3.2: IF the Client requests a TodoItem identifier that does not exist
    in the TodoStore, THEN THE TodoAPI SHALL return HTTP status 404 with an error message
    """
    response = client.get("/todos/999")
    
    assert response.status_code == 404
    error_data = response.json()
    assert "detail" in error_data



# Tests for PUT endpoint (Requirements: 4.1, 4.2, 4.3, 4.4)

def test_update_todo_full_update(client):
    """
    Requirement 4.1: WHEN the Client sends a PUT request with a valid TodoItem identifier
    and updated fields, THE TodoAPI SHALL update the TodoItem in the TodoStore and return
    the updated TodoItem with HTTP status 200
    """
    # Create a todo
    create_response = client.post("/todos", json={
        "title": "Original title",
        "description": "Original description"
    })
    todo_id = create_response.json()["id"]
    
    # Update all fields
    response = client.put(f"/todos/{todo_id}", json={
        "title": "Updated title",
        "description": "Updated description",
        "completed": True
    })
    
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == todo_id
    assert data["title"] == "Updated title"
    assert data["description"] == "Updated description"
    assert data["completed"] is True


def test_update_todo_partial_update(client):
    """
    Requirement 4.2: THE TodoAPI SHALL allow partial updates where only provided fields
    are modified
    """
    # Create a todo
    create_response = client.post("/todos", json={
        "title": "Original title",
        "description": "Original description"
    })
    todo_id = create_response.json()["id"]
    
    # Update only the completed status
    response = client.put(f"/todos/{todo_id}", json={
        "completed": True
    })
    
    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "Original title"  # Unchanged
    assert data["description"] == "Original description"  # Unchanged
    assert data["completed"] is True  # Changed


def test_update_todo_partial_title_only(client):
    """Test partial update with only title"""
    create_response = client.post("/todos", json={
        "title": "Old title",
        "description": "Keep this"
    })
    todo_id = create_response.json()["id"]
    
    response = client.put(f"/todos/{todo_id}", json={
        "title": "New title"
    })
    
    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "New title"
    assert data["description"] == "Keep this"
    assert data["completed"] is False


def test_update_todo_not_found(client):
    """
    Requirement 4.3: IF the Client sends a PUT request for a TodoItem identifier that
    does not exist, THEN THE TodoAPI SHALL return HTTP status 404 with an error message
    """
    response = client.put("/todos/999", json={
        "title": "Updated title"
    })
    
    assert response.status_code == 404
    error_data = response.json()
    assert "detail" in error_data


def test_update_todo_validation_error(client):
    """
    Requirement 4.4: THE TodoAPI SHALL validate updated field values and return
    HTTP status 422 for invalid data
    """
    # Create a todo
    create_response = client.post("/todos", json={"title": "Test"})
    todo_id = create_response.json()["id"]
    
    # Try to update with invalid data type for completed
    response = client.put(f"/todos/{todo_id}", json={
        "completed": "not_a_boolean"
    })
    
    assert response.status_code == 422



# Tests for DELETE endpoint (Requirements: 5.1, 5.2)

def test_delete_todo_success(client):
    """
    Requirement 5.1: WHEN the Client sends a DELETE request with a valid TodoItem identifier,
    THE TodoAPI SHALL remove the TodoItem from the TodoStore and return HTTP status 204
    """
    # Create a todo
    create_response = client.post("/todos", json={"title": "To be deleted"})
    todo_id = create_response.json()["id"]
    
    # Delete the todo
    response = client.delete(f"/todos/{todo_id}")
    
    assert response.status_code == 204
    
    # Verify it's actually deleted
    get_response = client.get(f"/todos/{todo_id}")
    assert get_response.status_code == 404


def test_delete_todo_not_found(client):
    """
    Requirement 5.2: IF the Client sends a DELETE request for a TodoItem identifier that
    does not exist, THEN THE TodoAPI SHALL return HTTP status 404 with an error message
    """
    response = client.delete("/todos/999")
    
    assert response.status_code == 404
    error_data = response.json()
    assert "detail" in error_data


def test_delete_todo_removes_from_list(client):
    """Verify that deleted todo is removed from the list of all todos"""
    # Create multiple todos
    client.post("/todos", json={"title": "Task 1"})
    create_response = client.post("/todos", json={"title": "Task 2"})
    client.post("/todos", json={"title": "Task 3"})
    
    todo_id = create_response.json()["id"]
    
    # Delete the middle one
    delete_response = client.delete(f"/todos/{todo_id}")
    assert delete_response.status_code == 204
    
    # Verify it's not in the list
    get_all_response = client.get("/todos")
    assert get_all_response.status_code == 200
    todos = get_all_response.json()
    assert len(todos) == 2
    assert all(todo["id"] != todo_id for todo in todos)
