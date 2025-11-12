import requests
import json

BASE_URL = "http://127.0.0.1:8000/api/v1"

def test_create_item():
    """Test creating a new item"""
    url = f"{BASE_URL}/items/"
    data = {
        "name": "Test Item",
        "description": "A test item",
        "quantity": 10,
        "price": 19.99
    }
    response = requests.post(url, json=data)
    print("Create Item:")
    print(f"Status Code: {response.status_code}")
    print("Response:", json.dumps(response.json(), indent=2))
    return response.json()

def test_list_items():
    """Test listing all items"""
    url = f"{BASE_URL}/items/"
    response = requests.get(url)
    print("\nList Items:")
    print(f"Status Code: {response.status_code}")
    print("Response:", json.dumps(response.json(), indent=2))
    return response.json()

def test_get_item(item_id: int):
    """Test getting a specific item"""
    url = f"{BASE_URL}/items/{item_id}"
    response = requests.get(url)
    print(f"\nGet Item {item_id}:")
    print(f"Status Code: {response.status_code}")
    print("Response:", json.dumps(response.json(), indent=2))
    return response.json()

def test_update_item(item_id: int):
    """Test updating an item"""
    url = f"{BASE_URL}/items/{item_id}"
    data = {
        "name": "Updated Test Item",
        "quantity": 15
    }
    response = requests.put(url, json=data)
    print(f"\nUpdate Item {item_id}:")
    print(f"Status Code: {response.status_code}")
    print("Response:", json.dumps(response.json(), indent=2))
    return response.json()

def test_update_inventory(item_id: int):
    """Test updating item inventory"""
    url = f"{BASE_URL}/items/{item_id}/inventory"
    data = {"quantity_change": -5}
    response = requests.post(url, params=data)
    print(f"\nUpdate Inventory for Item {item_id}:")
    print(f"Status Code: {response.status_code}")
    print("Response:", json.dumps(response.json(), indent=2))
    return response.json()

def test_delete_item(item_id: int):
    """Test deleting an item"""
    url = f"{BASE_URL}/items/{item_id}"
    response = requests.delete(url)
    print(f"\nDelete Item {item_id}:")
    print(f"Status Code: {response.status_code}")
    if response.status_code == 204:
        print("Item deleted successfully")
    return response.status_code

if __name__ == "__main__":
    # Run tests
    try:
        # Create a new item
        item = test_create_item()
        item_id = item['id']
        
        # List all items
        test_list_items()
        
        # Get the created item
        test_get_item(item_id)
        
        # Update the item
        test_update_item(item_id)
        
        # Update inventory
        test_update_inventory(item_id)
        
        # Delete the item
        test_delete_item(item_id)
        
    except Exception as e:
        print(f"\nAn error occurred: {str(e)}")
        print("Make sure the API server is running with 'python -m uvicorn src.interfaces.web.main:app --reload'")
        print("and that you've installed all required dependencies with 'pip install -r requirements.txt'")
        print("\nIf you're still having issues, please check the following:")
        print("1. The database file (inventory.db) is writable")
        print("2. All required environment variables are set")
        print("3. No other application is using port 8000")
