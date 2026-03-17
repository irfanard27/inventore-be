# Inventore - Inventory Management System

A Django REST API for comprehensive inventory management with transaction tracking, user authentication, and warehouse management capabilities.

## Overview

Inventore is a robust backend system that provides:
- **Inventory Management**: Track products with SKU, categories, and stock levels
- **Transaction System**: Manage restocking, sales, and adjustments with draft/completed workflow
- **User Authentication**: JWT-based secure authentication system
- **Warehouse Management**: Multi-warehouse support with location tracking
- **Advanced Search**: Filter, sort, and paginate inventory with multiple criteria
- **Bulk Operations**: CSV import for transactions and bulk data management

## Installation & Setup

### Prerequisites
- Python 3.8+
- PostgreSQL
- Virtual environment

### Local Development

1. **Clone and setup environment**
```bash
git clone <repository-url>
cd inventore-be
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

2. **Install dependencies**
```bash
pip install -r requirements.txt
```

3. **Environment setup**
Create a `.env` file in the root directory:
```env
SECRET_KEY=your-secret-key-here
DEBUG=True
DATABASE_URL=postgresql://username:password@localhost:5432/inventore_db
```

4. **Database setup**
```bash
# Create database
createdb inventore_db

# Run migrations
python manage.py makemigrations
python manage.py migrate

# Create superuser (optional)
python manage.py createsuperuser
```

5. **Run the development server**
```bash
python manage.py runserver
```

The API will be available at `http://localhost:8000`

## API Endpoints

### Authentication

#### Register User
- **POST** `/api/auth/register/`
- **Body**: 
  ```json
  {
    "name": "John Doe",
    "email": "john@example.com",
    "password": "securepassword123"
  }
  ```
- **Response**: 
  ```json
  {
    "message": "User registered successfully",
    "user": {
      "id": 1,
      "name": "John Doe",
      "email": "john@example.com"
    }
  }
  ```

#### Login
- **POST** `/api/auth/login/`
- **Body**: 
  ```json
  {
    "email": "john@example.com",
    "password": "securepassword123"
  }
  ```
- **Response**: 
  ```json
  {
    "message": "Login successful",
    "tokens": {
      "access": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
      "refresh": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9..."
    },
    "user": {
      "id": 1,
      "name": "John Doe",
      "email": "john@example.com"
    }
  }
  ```

### Inventory Management

#### List Inventory Items
- **GET** `/api/inventory/`
- **Query Parameters**:
  - `search` (string): Search by name or SKU
  - `category_id` (int): Filter by category
  - `warehouse_id` (int): Filter by warehouse
  - `stock_status` (string): Filter by stock status (`in_stock`, `low_stock`, `out_of_stock`)
  - `sort_by` (string): Sort by (`name`, `quantity`, `updated`, `created`)
  - `page` (int): Page number (default: 1)
  - `page_size` (int): Items per page (default: 10, max: 100)
- **Response**: 
  ```json
  {
    "count": 150,
    "next": "http://localhost:8000/api/inventory/?page=2",
    "previous": null,
    "inventory": [
      {
        "id": 1,
        "sku": "LAPTOP-001",
        "name": "Gaming Laptop",
        "category": {"id": 1, "name": "Electronics"},
        "warehouse": {"id": 1, "name": "Main Warehouse"},
        "quantity_on_hand": 25,
        "reorder_threshold": 10,
        "stock_status": "in_stock",
        "created_at": "2024-01-15T10:30:00Z",
        "updated_at": "2024-01-20T14:22:00Z"
      }
    ],
    "filters_applied": {
      "search": null,
      "category_id": null,
      "warehouse_id": null,
      "stock_status": null,
      "sort_by": "updated"
    }
  }
  ```

#### Create Inventory Item
- **POST** `/api/inventory/create/`
- **Headers**: `Authorization: Bearer <access_token>`
- **Body**: 
  ```json
  {
    "sku": "DESK-004",
    "name": "Office Desk",
    "category": 1,
    "warehouse": 1,
    "quantity_on_hand": 15,
    "reorder_threshold": 5
  }
  ```
- **Response**: 
  ```json
  {
    "message": "Inventory item created successfully",
    "inventory": {
      "id": 4,
      "sku": "DESK-004",
      "name": "Office Desk",
      "category": {"id": 1, "name": "Furniture"},
      "warehouse": {"id": 1, "name": "Main Warehouse"},
      "quantity_on_hand": 15,
      "reorder_threshold": 5,
      "stock_status": "in_stock",
      "created_at": "2024-01-22T09:15:00Z",
      "updated_at": "2024-01-22T09:15:00Z"
    },
    "created_by": "john@example.com"
  }
  ```

#### Get Inventory by ID
- **GET** `/api/inventory/{inventory_id}/`
- **Headers**: `Authorization: Bearer <access_token>`
- **Response**: 
  ```json
  {
    "inventory": {
      "id": 1,
      "sku": "LAPTOP-001",
      "name": "Gaming Laptop",
      "category": {"id": 1, "name": "Electronics"},
      "warehouse": {"id": 1, "name": "Main Warehouse"},
      "quantity_on_hand": 25,
      "reorder_threshold": 10,
      "stock_status": "in_stock",
      "created_at": "2024-01-15T10:30:00Z",
      "updated_at": "2024-01-20T14:22:00Z"
    }
  }
  ```

#### Get Inventory by SKU
- **GET** `/api/inventory/sku/{sku}/`
- **Headers**: `Authorization: Bearer <access_token>`
- **Response**: Same as get by ID

#### Update Inventory Item
- **PUT** `/api/inventory/{inventory_id}/update/`
- **Headers**: `Authorization: Bearer <access_token>`
- **Body**: 
  ```json
  {
    "name": "Updated Gaming Laptop",
    "quantity_on_hand": 30,
    "reorder_threshold": 15
  }
  ```
- **Response**: 
  ```json
  {
    "message": "Inventory item updated successfully",
    "inventory": {
      "id": 1,
      "sku": "LAPTOP-001",
      "name": "Updated Gaming Laptop",
      "category": {"id": 1, "name": "Electronics"},
      "warehouse": {"id": 1, "name": "Main Warehouse"},
      "quantity_on_hand": 30,
      "reorder_threshold": 15,
      "stock_status": "in_stock",
      "created_at": "2024-01-15T10:30:00Z",
      "updated_at": "2024-01-22T11:45:00Z"
    }
  }
  ```

#### Delete Inventory Item
- **DELETE** `/api/inventory/{inventory_id}/delete/`
- **Headers**: `Authorization: Bearer <access_token>`
- **Response**: 
  ```json
  {
    "message": "Inventory item deleted successfully"
  }
  ```

#### Get Low Stock Items
- **GET** `/api/inventory/low-stock/`
- **Headers**: `Authorization: Bearer <access_token>`
- **Response**: 
  ```json
  {
    "low_stock_items": [
      {
        "id": 2,
        "sku": "MOUSE-002",
        "name": "Wireless Mouse",
        "category": {"id": 1, "name": "Electronics"},
        "warehouse": {"id": 1, "name": "Main Warehouse"},
        "quantity_on_hand": 3,
        "reorder_threshold": 10,
        "stock_status": "low_stock"
      }
    ]
  }
  ```

### Transaction Management

#### List Transactions
- **GET** `/api/transactions/`
- **Headers**: `Authorization: Bearer <access_token>`
- **Query Parameters**:
  - `status` (string): Filter by status (`draft`, `completed`, `rejected`)
  - `transaction_type` (string): Filter by type (`restock`, `sale`, `adjustment`)
  - `inventory_id` (int): Filter by inventory item
  - `sort_by` (string): Sort by (`created`, `updated`, `timestamp`, `quantity`)
  - `page` (int): Page number (default: 1)
  - `page_size` (int): Items per page (default: 20, max: 100)
- **Response**: 
  ```json
  {
    "count": 45,
    "next": "http://localhost:8000/api/transactions/?page=2",
    "previous": null,
    "transactions": [
      {
        "id": 1,
        "inventory": {
          "id": 1,
          "sku": "LAPTOP-001",
          "name": "Gaming Laptop"
        },
        "transaction_type": "restock",
        "quantity": 50,
        "status": "completed",
        "timestamp": "2024-01-20T10:00:00Z",
        "notes": "Monthly restock",
        "created_at": "2024-01-20T09:30:00Z",
        "updated_at": "2024-01-20T10:15:00Z"
      }
    ],
    "filters_applied": {
      "status": null,
      "transaction_type": null,
      "inventory_id": null,
      "sort_by": "created"
    }
  }
  ```

#### Create Draft Transaction
- **POST** `/api/transactions/create/`
- **Headers**: `Authorization: Bearer <access_token>`
- **Body**: 
  ```json
  {
    "inventory_sku": "LAPTOP-001",
    "transaction_type": "sale",
    "quantity": 5,
    "timestamp": "2024-01-22T14:30:00Z",
    "notes": "Bulk customer order"
  }
  ```
- **Response**: 
  ```json
  {
    "message": "Draft transaction created successfully",
    "transaction": {
      "id": 46,
      "inventory": {
        "id": 1,
        "sku": "LAPTOP-001",
        "name": "Gaming Laptop"
      },
      "transaction_type": "sale",
      "quantity": 5,
      "status": "draft",
      "timestamp": "2024-01-22T14:30:00Z",
      "notes": "Bulk customer order",
      "created_at": "2024-01-22T14:25:00Z",
      "updated_at": "2024-01-22T14:25:00Z"
    }
  }
  ```

#### Update Draft Transaction
- **PUT** `/api/transactions/{transaction_id}/`
- **Headers**: `Authorization: Bearer <access_token>`
- **Body**: 
  ```json
  {
    "quantity": 3,
    "notes": "Updated customer order"
  }
  ```
- **Response**: 
  ```json
  {
    "message": "Transaction updated successfully",
    "transaction": {
      "id": 46,
      "inventory": {
        "id": 1,
        "sku": "LAPTOP-001",
        "name": "Gaming Laptop"
      },
      "transaction_type": "sale",
      "quantity": 3,
      "status": "draft",
      "timestamp": "2024-01-22T14:30:00Z",
      "notes": "Updated customer order",
      "created_at": "2024-01-22T14:25:00Z",
      "updated_at": "2024-01-22T14:35:00Z"
    }
  }
  ```

#### Complete Transaction
- **POST** `/api/transactions/{transaction_id}/complete/`
- **Headers**: `Authorization: Bearer <access_token>`
- **Body**: 
  ```json
  {
    "confirm": true
  }
  ```
- **Response**: 
  ```json
  {
    "message": "Transaction completed successfully",
    "transaction": {
      "id": 46,
      "inventory": {
        "id": 1,
        "sku": "LAPTOP-001",
        "name": "Gaming Laptop"
      },
      "transaction_type": "sale",
      "quantity": 3,
      "status": "completed",
      "timestamp": "2024-01-22T14:30:00Z",
      "notes": "Updated customer order",
      "created_at": "2024-01-22T14:25:00Z",
      "updated_at": "2024-01-22T14:40:00Z"
    }
  }
  ```

#### Bulk Import Transactions
- **POST** `/api/transactions/bulk-import/`
- **Headers**: `Authorization: Bearer <access_token>`
- **Body**: 
  ```json
  {
    "file": <CSV file>
  }
  ```
- **CSV Format**:
  ```csv
  inventory_sku,transaction_type,quantity,timestamp,notes
  LAPTOP-001,restock,100,2024-01-22 10:00:00,Monthly stock
  MOUSE-002,sale,25,2024-01-22 11:00:00,Retail sales
  ```
- **Response**: 
  ```json
  {
    "message": "Bulk import completed",
    "summary": {
      "total_rows": 150,
      "accepted_rows": 142,
      "rejected_rows": 8,
      "success_rate": "94.7%"
    },
    "errors": [
      {
        "row": 15,
        "error": "Invalid SKU: NONEXISTENT-001"
      }
    ]
  }
  ```

## Docker Deployment

### Using Docker Compose

1. **Create `docker-compose.yml`**
```yaml
version: '3.8'

services:
  db:
    image: postgres:15
    environment:
      POSTGRES_DB: inventore_db
      POSTGRES_USER: postgres
      POSTGRES_PASSWORD: password
    volumes:
      - postgres_data:/var/lib/postgresql/data
    ports:
      - "5432:5432"

  web:
    build: .
    command: python manage.py runserver 0.0.0.0:8000
    volumes:
      - .:/app
    ports:
      - "8000:8000"
    depends_on:
      - db
    environment:
      - DEBUG=False
      - DATABASE_URL=postgresql://postgres:password@db:5432/inventore_db

volumes:
  postgres_data:
```

2. **Create `Dockerfile`**
```dockerfile
FROM python:3.11

WORKDIR /app

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

EXPOSE 8000

CMD ["python", "manage.py", "runserver", "0.0.0.0:8000"]
```

3. **Build and run**
```bash
# Build and start services
docker-compose up --build

# Run migrations (in separate terminal)
docker-compose exec web python manage.py makemigrations
docker-compose exec web python manage.py migrate

# Create superuser (optional)
docker-compose exec web python manage.py createsuperuser
```

The application will be available at `http://localhost:8000`

### Production Docker Deployment

For production, consider using:
- **Gunicorn** as WSGI server instead of Django's development server
- **Nginx** as reverse proxy
- **Environment variables** for sensitive data
- **Health checks** and monitoring

Example production Dockerfile:
```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install -r requirements.txt gunicorn

COPY . .

EXPOSE 8000

CMD ["gunicorn", "--bind", "0.0.0.0:8000", "core.wsgi:application"]
```

## Features

- **JWT Authentication**: Secure token-based authentication
- **Role-based Access**: Different permissions for different user types
- **Real-time Stock Tracking**: Automatic stock status updates
- **Transaction Workflow**: Draft → Complete/Reject workflow
- **Advanced Search**: Multi-criteria filtering and sorting
- **Pagination**: Efficient handling of large datasets
- **CSV Import**: Bulk transaction import with validation
- **Error Handling**: Comprehensive error responses
- **Data Validation**: Input validation at multiple levels

## Technology Stack

- **Backend**: Django 6.0.3
- **API Framework**: Django REST Framework 3.14.0
- **Database**: PostgreSQL
- **Authentication**: JWT (PyJWT)
- **Password Hashing**: bcrypt
- **ASGI Server**: Django ASGI

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## License

This project is licensed under the MIT License.
