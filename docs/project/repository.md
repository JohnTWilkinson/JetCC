# Repository
The repository is an abstraction on top of the database. It's job is to provide easy to call and understand functions to access low level database functionality. There is a repository for inventory, customers, work orders, equipment, and users. See their specific section for details.

## Inventory
Helps manage parts that the shop may or may not have in stock.

| Function | Inputs | Outputs | Errors | Description |
| ------------- | -------------- | -------------- | -------- | -------- |
| get_inventory_part_by_id()| part_id: uuid| ? | None | Gets an inventory part matching a given part id |

