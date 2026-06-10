# FastAPI App

A project boilerplate for a FastAPI application.

What are included in the project?

* FastAPI application with a simple CRUD API.
* Use SQL to interact with the database.
* Unit and integration tests using a postgres container.

What are excluded in the project?

* We are not using data model migration in order to just use straight SQL in bid to keep the project simple.

## Setup

### Launch Postgres

1. Launch Postgres:

   ```bash
   $ docker compose up postgres
   ```

1. Launch another shell and can connect to Postgres from there:

   ```bash
   $ docker exec -it postgres psql postgres://appuser:apppassword@localhost/db
   psql (16.14)
   Type "help" for help.
   df=# -- List all databases
   df=# \l
   df=# -- List all tables
   df=# \dt
   db=# SELECT * FROM locations;
                     id                  |     name     | latitude | longitude |              tags              
   --------------------------------------+--------------+----------+-----------+----------------------
    1745c6ff-5267-41d3-9ce1-ef3270bb079c | Tokyo        |  35.6895 |  139.6917 | {city,capital,Asia}            
    4b2b0f6d-f612-4bb0-aa77-ab2f5b2a724a | Beijing      |  36.9042 |  116.4074 | {city,capital,Asia}            
   ```

1. Tear down the postgres container when you are done with the database.

   ```shell
   $ docker compose down postgres
   ```

### Launch the FastAPI app and Postgres Containers

Do this to develop the app. The setup is configured to automatically reload whenever changes are made to the code.

1. Launch the app and database.

   ```shell
   $ # Preferred way to start the dev environment.
   $ make dev
   $ # We can also start the dev environment via docker.
   $ docker compose up
   ```

1. If something goes wrong, and you need to interrupt the containers manually, use the `dev-down` target in the `Makefile` to tear down the containers.

   ```shell
   $ make dev-down
   ```
   
### Run the Tests

In the age of containers, it makes sense to run the tests against an actual database rather than mock a database setup, thereby providing much more precise test results and coverage. This project spins up a postgres container that can be used by the tests for testing against the database.

1. Start the test run. This will spin up a postgres container, run the tests, and tear down the postgres container after the tests are done.

   ```shell
   $ make test
   ```
   
1. If something goes wrong, and you need to interrupt the containers manually, use the `test-down` target in the `Makefile` to tear down the containers.

   ```shell
   $ make test-down
   ```
