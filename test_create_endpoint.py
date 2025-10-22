"""Quick test to verify POST endpoint implementation"""
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

def test_create_todo():
    # Test creating a todo with title and description
    response = client.post("/todos", json={
        "title": "Test Task",
        "description": "This is a test task"
    })
    
    assert response.status_code == 201
    data = response.json()
    assert data["id"] == 1
    assert data["title"] == "Test Task"
    assert data["description"] == "This is a test task"
    assert data["completed"] == False
    print("✓ Test 1 passed: Create todo with title and description")

def test_create_todo_without_description():
    # Test creating a todo with only title
    response = client.post("/todos", json={
        "title": "Another Task"
    })
    
    assert response.status_code == 201
    data = response.json()
    assert data["id"] == 2
    assert data["title"] == "Another Task"
    assert data["description"] is None
    assert data["completed"] == False
    print("✓ Test 2 passed: Create todo without description")

def test_create_todo_without_title():
    # Test validation error when title is missing
    response = client.post("/todos", json={
        "description": "No title provided"
    })
    
    assert response.status_code == 422
    print("✓ Test 3 passed: Validation error for missing title")

if __name__ == "__main__":
    test_create_todo()
    test_create_todo_without_description()
    test_create_todo_without_title()
    print("\n✅ All tests passed!")
