Follow these three steps to build the containers, populate the database, and run the server.

Don't forget to populate your .env with whatever values you want before starting :)

### 1. Build the Docker Image

Build the `web` service image using the Dockerfile.

```bash
docker-compose build
```

### 2. Ingest Initial Data

Run the management command to read the data from the provided Excel files and populate the PostgreSQL database.

```bash
docker-compose run web python manage.py ingest_data
```

### 3. Run the Server

Start the application. The API will be available at http://localhost:8000/

```bash
docker-compose up
```
