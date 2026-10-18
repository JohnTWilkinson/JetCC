Backend tests
=============

The suite covers Python services, repositories, SQLAlchemy models, and SQLite integrity.
All test code lives here and calls the backend directly.

Run everything
--------------

From the repository root, use your Conda environment to run all files:

    python -m pytest -c src/Tests/pytest.ini src/Tests -v


Run one file or one test:

    python -m pytest -c src/Tests/pytest.ini src/Tests/test_database.py -v
    python -m pytest -c src/Tests/pytest.ini src/Tests/test_customers.py::test_add_customer_returns_id_and_commits -v

What is covered
---------------

test_database.py
  Coverage: Initialization, configured URL, required/unique fields, foreign keys,
  rollback, timestamps, and contact enums.

test_customers.py
  Coverage: Customer creation/search/listing, service return values and validation,
  address persistence and cascades.

test_inventory.py
  Coverage: Inventory listing, service validation/forwarding, service/repository
  signature compatibility, and valid stored quantities.

test_equipment.py
  Coverage: Owner/brand/type relationships, invalid references, duplicate associations,
  and deletion constraints.

test_work_orders.py
  Coverage: Defaults, enums, creator/equipment references, filtering, required
  complaints, and deletion constraints.

test_users.py
  Coverage: User defaults and role membership, replacement, and uniqueness.

test_security.py
  Coverage: Literal handling of quoted/SQL-looking customer names in repository writes
  and searches.


Isolation and results
---------------------

Every test gets a temporary working directory and DATABASE_URL. The real database engine
module is loaded afresh. Repositories use that temporary engine's Session factory; their
actual model imports, queries, commits, and return values are tested. The checked-in
database files are not used or edited.

- PASSED: the documented assertions succeeded.
- FAILED: an assertion or application call failed; inspect the traceback.
- ERROR: setup or cleanup failed before the test could finish.

Current application defects remain real failures. There are no skipped placeholder tests
and no expected-failure markers concealing these problems. Some service tests express
the previously agreed intended behavior (returning customer results and rejecting blank
required text); the current services do not yet implement it. Str-only APIs are not
assigned an invented None-input exception policy.

SQLAlchemy ORM warnings are treated as errors so broken mappings or relationship usage
cannot pass unnoticed. Application source was not modified during this review.