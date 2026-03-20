# FlowCRM — Learning Log

## Modular Requirements (`requirements/` folder)
Instead of a single `requirements.txt` file at the root, we use a dedicated folder to separate dependencies by environment.

*   **`base.txt`**: Core libraries needed for the app to function (Django, DRF, Database drivers).
*   **`development.txt`**: Includes everything in `base.txt` via `-r base.txt` plus coding tools like `pytest` or `debug-toolbar`.
*   **`production.txt`**: Includes `base.txt` plus production-ready servers like `gunicorn`.

**Benefits:**
1.  **Security**: Prevents development tools or test runners from being installed on a live server.
2.  **Efficiency**: Production environment stays "lean" and fast to build.
3.  **Organization**: Makes it clear which package is used for what purpose.
