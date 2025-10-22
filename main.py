from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional, Dict, List

app = FastAPI(
    title="Todo List API",
    description="A simple todo list API built with FastAPI",
    version="1.0.0"
)

# In-memory storage
todos_db: Dict[int, "TodoItem"] = {}
todo_id_counter: int = 1


# Pydantic models
class TodoCreate(BaseModel):
    title: str
    description: Optional[str] = None


class TodoUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    completed: Optional[bool] = None


class TodoItem(BaseModel):
    id: int
    title: str
    description: Optional[str] = None
    completed: bool = False


@app.get("/")
def root():
    return {"message": "Welcome to Todo List API. Visit /docs for API documentation."}


@app.post("/todos", response_model=TodoItem, status_code=201)
def create_todo(todo: TodoCreate):
    """Create a new todo item"""
    global todo_id_counter
    
    # Generate unique ID
    todo_id = todo_id_counter
    todo_id_counter += 1
    
    # Create TodoItem with generated ID and default completed status
    new_todo = TodoItem(
        id=todo_id,
        title=todo.title,
        description=todo.description,
        completed=False
    )
    
    # Store in memory
    todos_db[todo_id] = new_todo
    
    return new_todo


@app.get("/todos", response_model=List[TodoItem], status_code=200)
def get_all_todos():
    """Retrieve all todo items"""
    # Return all TodoItem records from storage
    # Handles empty list case by returning empty array
    return list(todos_db.values())


@app.get(
    "/todos/{todo_id}", 
    response_model=TodoItem, 
    status_code=200,
    responses={
        404: {"description": "Todo not found"}
    }
)
def get_todo_by_id(todo_id: int):
    """Retrieve a specific todo item by ID"""
    # Check if todo exists in storage
    if todo_id not in todos_db:
        raise HTTPException(status_code=404, detail="Todo not found")
    
    # Return the TodoItem if found
    return todos_db[todo_id]


@app.put(
    "/todos/{todo_id}", 
    response_model=TodoItem, 
    status_code=200,
    responses={
        404: {"description": "Todo not found"}
    }
)
def update_todo(todo_id: int, todo_update: TodoUpdate):
    """Update an existing todo item"""
    # Check if todo exists in storage
    if todo_id not in todos_db:
        raise HTTPException(status_code=404, detail="Todo not found")
    
    # Get existing todo
    existing_todo = todos_db[todo_id]
    
    # Update only provided fields (partial update)
    update_data = todo_update.model_dump(exclude_unset=True)
    updated_todo = existing_todo.model_copy(update=update_data)
    
    # Store updated todo back in memory
    todos_db[todo_id] = updated_todo
    
    return updated_todo


@app.delete(
    "/todos/{todo_id}", 
    status_code=204,
    responses={
        404: {"description": "Todo not found"}
    }
)
def delete_todo(todo_id: int):
    """Delete a todo item by ID"""
    # Check if todo exists in storage
    if todo_id not in todos_db:
        raise HTTPException(status_code=404, detail="Todo not found")
    
    # Remove TodoItem from storage
    del todos_db[todo_id]
    
    # Return 204 No Content (FastAPI handles this automatically)
