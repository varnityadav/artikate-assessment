# Backend Assessment

## Setup Instructions
1. Ensure Redis is installed and running locally (`redis-server`).
2. Create a virtual environment: `python3 -m venv venv`
3. Activate it: `source venv/bin/activate`
4. Install dependencies: `pip install -r requirements.txt`
5. Run migrations: `python manage.py migrate`

## Running the Application
* **Django Server**: `python manage.py runserver`
* **Celery Worker**: `celery -A core worker -l info`