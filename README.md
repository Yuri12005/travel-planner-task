# Travel Planner API
## Tech Stack

- Python
- Flask
- Flask-SQLAlchemy
- Flask-Migrate
- SQLite
- Requests

## Features

### Travel Projects

- Create a travel project
- Create a travel project with places in one request
- List all travel projects
- Get a single travel project
- Update travel project information
- Delete a travel project
- Prevent deleting a project if any place is marked as visited

### Project Places

- Add a place to an existing project
- Validate place existence using the Art Institute of Chicago API
- List all places for a project
- Get a single place within a project
- Update place notes
- Mark a place as visited
- Automatically mark a project as completed when all places are visited
- Prevent duplicate places in the same project
- Limit each project to a maximum of 10 places

## API

When a place is added, the backend validates that the artwork exists in the external API before saving it to the database.

## Setup Instructions

### 1. Clone the repository and choose folder

```bash
git clone https://github.com/Yuri12005/travel-planner-task.git
cd travel_planner
```

### 2. Create and activate virtual environment

For Windows PowerShell:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

For macOS/Linux:

```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Apply database migrations

```bash
flask --app run.py db upgrade
```

### 5. Start the application

```bash
python run.py
```

The API will be available at:

```txt
http://127.0.0.1:5000
```

## API Endpoints

### Travel Projects

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/projects` | Create a project |
| GET | `/api/projects` | List all projects |
| GET | `/api/projects/<project_id>` | Get a single project |
| PATCH | `/api/projects/<project_id>` | Update a project |
| DELETE | `/api/projects/<project_id>` | Delete a project |

### Project Places

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/projects/<project_id>/places` | Add a place to a project |
| GET | `/api/projects/<project_id>/places` | List all places for a project |
| GET | `/api/projects/<project_id>/places/<place_id>` | Get a single place |
| PATCH | `/api/projects/<project_id>/places/<place_id>` | Update place notes or visited status |
| DELETE | `/api/projects/<project_id>/places/<place_id>` | Delete a place from a project |

## Example Requests

### Create a project

```json
{
  "name": "Chicago",
  "description": "Museums and architecture",
  "start_date": "2026-06-10"
}
```

### Create a project with places

```json
{
  "name": "Chicago",
  "description": "Museums and architecture",
  "start_date": "2026-06-10",
  "places": [
    {
      "external_place_id": 129884,
      "notes": "Want to see"
    },
    {
      "external_place_id": 27992,
      "notes": "Important"
    }
  ]
}
```

### Add a place to an existing project

```json
{
  "external_place_id": 129884,
  "notes": "Want to see this artwork"
}
```

### Update a project

```json
{
  "name": "Updated Chicago Trip",
  "description": "Updated description",
  "start_date": "2026-07-01"
}
```

### Update place notes

```json
{
  "notes": "Updated notes"
}
```

### Mark place as visited

```json
{
  "visited": true
}
```

## Postman Collection

The Postman collection is included in this repository:

```txt
Travel Planner.postman_collection.json
```