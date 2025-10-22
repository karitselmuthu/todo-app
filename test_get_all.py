from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

# Test 1: Get all todos when empty
response = client.get("/todos")
print(f"Test 1 - Empty list: Status {response.status_code}, Body: {response.json()}")
assert response.status_code == 200
assert response.json() == []

# Test 2: Create a todo and retrieve all
create_response = client.post("/todos", json={"title": "Test Todo", "description": "Test description"})
print(f"Test 2 - Created todo: {create_response.json()}")

response = client.get("/todos")
print(f"Test 2 - Get all with one item: Status {response.status_code}, Body: {response.json()}")
assert response.status_code == 200
assert len(response.json()) == 1
assert response.json()[0]["title"] == "Test Todo"

# Test 3: Create another todo and retrieve all
create_response2 = client.post("/todos", json={"title": "Second Todo"})
print(f"Test 3 - Created second todo: {create_response2.json()}")

response = client.get("/todos")
print(f"Test 3 - Get all with two items: Status {response.status_code}, Body: {response.json()}")
assert response.status_code == 200
assert len(response.json()) == 2

print("\n✓ All tests passed!")
