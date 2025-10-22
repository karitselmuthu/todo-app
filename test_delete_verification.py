from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

# Test 1: Create a todo and delete it successfully
response = client.post("/todos", json={"title": "Test Todo"})
assert response.status_code == 201
todo_id = response.json()["id"]
print(f"✓ Created todo with ID {todo_id}")

delete_response = client.delete(f"/todos/{todo_id}")
assert delete_response.status_code == 204
print(f"✓ Deleted todo returns 204 status")

# Verify it's actually deleted
get_response = client.get(f"/todos/{todo_id}")
assert get_response.status_code == 404
print(f"✓ Deleted todo returns 404 when accessed")

# Test 2: Try to delete non-existent todo
not_found_response = client.delete("/todos/999")
assert not_found_response.status_code == 404
print(f"✓ Non-existent todo returns 404 status")

print("\n✅ All DELETE endpoint tests passed!")
