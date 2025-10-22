"""
Test API documentation endpoints
Requirements: 6.1, 6.2, 6.3
"""
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)


def test_swagger_ui_docs_endpoint():
    """
    Requirement 6.1: THE TodoAPI SHALL provide interactive API documentation 
    at the /docs endpoint using Swagger UI
    """
    response = client.get("/docs")
    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]
    # Verify it contains Swagger UI elements
    assert "swagger-ui" in response.text.lower()


def test_redoc_documentation_endpoint():
    """
    Requirement 6.2: THE TodoAPI SHALL provide alternative API documentation 
    at the /redoc endpoint using ReDoc
    """
    response = client.get("/redoc")
    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]
    # Verify it contains ReDoc elements
    assert "redoc" in response.text.lower()


def test_openapi_schema_includes_all_endpoints():
    """
    Requirement 6.3: THE TodoAPI SHALL include request and response schemas 
    in the API documentation for all endpoints
    """
    response = client.get("/openapi.json")
    assert response.status_code == 200
    
    openapi_schema = response.json()
    
    # Verify OpenAPI structure
    assert "openapi" in openapi_schema
    assert "info" in openapi_schema
    assert "paths" in openapi_schema
    
    paths = openapi_schema["paths"]
    
    # Verify all CRUD endpoints are documented
    assert "/todos" in paths
    assert "/todos/{todo_id}" in paths
    
    # Verify POST /todos endpoint
    assert "post" in paths["/todos"]
    post_endpoint = paths["/todos"]["post"]
    assert "requestBody" in post_endpoint
    assert "responses" in post_endpoint
    assert "201" in post_endpoint["responses"]
    
    # Verify GET /todos endpoint
    assert "get" in paths["/todos"]
    get_all_endpoint = paths["/todos"]["get"]
    assert "responses" in get_all_endpoint
    assert "200" in get_all_endpoint["responses"]
    
    # Verify GET /todos/{todo_id} endpoint
    assert "get" in paths["/todos/{todo_id}"]
    get_one_endpoint = paths["/todos/{todo_id}"]["get"]
    assert "parameters" in get_one_endpoint
    assert "responses" in get_one_endpoint
    assert "200" in get_one_endpoint["responses"]
    assert "404" in get_one_endpoint["responses"]
    
    # Verify PUT /todos/{todo_id} endpoint
    assert "put" in paths["/todos/{todo_id}"]
    put_endpoint = paths["/todos/{todo_id}"]["put"]
    assert "requestBody" in put_endpoint
    assert "responses" in put_endpoint
    assert "200" in put_endpoint["responses"]
    assert "404" in put_endpoint["responses"]
    
    # Verify DELETE /todos/{todo_id} endpoint
    assert "delete" in paths["/todos/{todo_id}"]
    delete_endpoint = paths["/todos/{todo_id}"]["delete"]
    assert "responses" in delete_endpoint
    assert "204" in delete_endpoint["responses"]
    assert "404" in delete_endpoint["responses"]


def test_openapi_schema_includes_all_models():
    """
    Requirement 6.3: Verify all schemas (TodoItem, TodoCreate, TodoUpdate) 
    appear in the API documentation
    """
    response = client.get("/openapi.json")
    assert response.status_code == 200
    
    openapi_schema = response.json()
    
    # Verify components/schemas section exists
    assert "components" in openapi_schema
    assert "schemas" in openapi_schema["components"]
    
    schemas = openapi_schema["components"]["schemas"]
    
    # Verify all data models are documented
    assert "TodoItem" in schemas
    assert "TodoCreate" in schemas
    assert "TodoUpdate" in schemas
    
    # Verify TodoItem schema structure
    todo_item_schema = schemas["TodoItem"]
    assert "properties" in todo_item_schema
    assert "id" in todo_item_schema["properties"]
    assert "title" in todo_item_schema["properties"]
    assert "description" in todo_item_schema["properties"]
    assert "completed" in todo_item_schema["properties"]
    
    # Verify TodoCreate schema structure
    todo_create_schema = schemas["TodoCreate"]
    assert "properties" in todo_create_schema
    assert "title" in todo_create_schema["properties"]
    assert "description" in todo_create_schema["properties"]
    assert "required" in todo_create_schema
    assert "title" in todo_create_schema["required"]
    
    # Verify TodoUpdate schema structure
    todo_update_schema = schemas["TodoUpdate"]
    assert "properties" in todo_update_schema
    assert "title" in todo_update_schema["properties"]
    assert "description" in todo_update_schema["properties"]
    assert "completed" in todo_update_schema["properties"]
