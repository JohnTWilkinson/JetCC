# File Structure
docs/
├── where you are...
src/
│
├── app.py (If Main Run)
├── config.py (may stay blank for now)
├── requirements.txt (Environment stuff that is needed)
│
├── database/ (Database Code)
│   ├── database.py (Connection file for database)
│   └── shop.db
│
├── models/ (Database Table Design)
│   ├── customer.py
│   ├── equipment.py
│   ├── inventory.py
│   ├── work_order.py
│   └── etc...
│
├── routes/ (Flask Routes)
│   ├── customer_routes.py
│   ├── equipment_routes.py
│   ├── inventory_routes.py
│   └── work_order_routes.py
│
├── services/ (Handles Business Logic gets information from repository files)
│   ├── customer_service.py
│   ├── equipment_service.py
│   ├── inventory_service.py
│   ├── users_service.py
│   └── work_order_service.py
│
├── repositories/ ( actually pulls the information from the database)
│   ├── customer_repository.py
│   ├── equipment_repository.py
│   ├── inventory_repository.py
│   ├── users_repository.py
│   └── work_order_repository.py
│
├── templates/ (Front end GUI)
│   ├── base.html
│   ├── dashboard.html
│   │
│   ├── customers/
│   │   ├── customer_list.html
│   │   ├── customer_add.html
│   │   └── customer_view.html
│   │
│   ├── equipment/
│   │   ├── equipment_add.html
│   │   └── equipment_view.html
│   │
│   ├── inventory/
│   │   ├── inventory_list.html
│   │   └── inventory_add.html
│   │
│   └── work_orders/
│       ├── work_order_list.html
│       ├── work_order_add.html
│       └── work_order_view.html
│
├── static/
│   ├── css/
│   │   └── style.css
│   ├── js/
│   │   └── main.js
│   └── images/
│
└── tests/ (Software tests)
    ├── test_customers.py
    ├── test_inventory.py
    └── test_work_orders.py
