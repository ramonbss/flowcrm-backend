# FlowCRM - Backend

> **Note:** This project is created strictly for **educational purposes**.

## Overview
This is the backend system for FlowCRM. It powers the core business logic, handles data persistence, provides RESTful endpoints for the frontend, and manages background tasks asynchronously.

## Technologies Used
- **Python & Django**: A high-level Python web framework that encourages rapid design.
- **Django REST Framework (DRF)**: An essential toolkit for building Web APIs in Django.
- **PostgreSQL**: The primary relational database used for scalable data storage.
- **Redis**: An in-memory data store, heavily utilized here as the message broker for Celery.
- **Celery & Celery Beat**: Used for executing heavy background processes and scheduling periodic tasks.
- **Flower**: A real-time web-based monitoring and administration dashboard for Celery.
- **Docker & Docker Compose**: Complete containerization of the app and its related services for consistent deployment.

## Getting Started

### Prerequisites
You can run this project locally using a virtual environment or directly via Docker.

### Local Development (Without Docker)
1. Install Python dependencies:
   ```bash
   pip install -r requirements/base.txt
   ```
2. Apply the database migrations:
   ```bash
   python manage.py migrate
   ```
3. Run the Django development server:
   ```bash
   python manage.py runserver
   ```

### Docker Setup
The recommended approach to run the backend along with its infrastructure (Database, Redis, Celery workers) is using Docker Compose. A configuration file `docker-compose.full-stack.yml` is provided in the project root to spin up the entire ecosystem with a single command:
```bash
docker compose -f docker-compose.full-stack.yml up --build
```
