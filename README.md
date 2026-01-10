# async-fastapi-test

## Quick start

1. Create `.env` in the project root with the required settings:

```bash
APP_DB_HOST=localhost
APP_DB_PORT=5432
APP_DB_USER=postgres
APP_DB_PASSWORD=postgres
APP_DB_NAME=async_fastapi_test
APP_DB_AUTO_CREATE=true
```

2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Run the API:

```bash
uvicorn app.main:app --reload
```

Optional Celery worker for background normalization:

```bash
celery -A app.core.celery_app.celery_app worker --loglevel=info
```

## Endpoints

ShipEngine-style address endpoints:

- `POST /v1/addresses/validate`
- `PUT /v1/addresses/recognize`

CRUD endpoints to demonstrate full DB flow:

- `GET /v1/addresses`
- `POST /v1/addresses`
- `GET /v1/addresses/{address_id}`
- `PUT /v1/addresses/{address_id}`
- `DELETE /v1/addresses/{address_id}`

Example validation request:

```bash
curl -X POST http://localhost:8000/v1/addresses/validate \
  -H "Content-Type: application/json" \
  -d '[{"name":"Mickey and Minnie Mouse","phone":"714-781-4565","company_name":"The Walt Disney Company","address_line1":"500 South Buena Vista Street","city_locality":"Burbank","state_province":"CA","postal_code":91521,"country_code":"US"}]'
```

Example recognize request:

```bash
curl -X PUT http://localhost:8000/v1/addresses/recognize \
  -H "Content-Type: application/json" \
  -d '{"text":"Margie McMiller at 3800 North Lamar suite 200 in austin, tx 78652"}'
```
