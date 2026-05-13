# FlowCRM — Learning Log

## Modular Requirements (`requirements/` folder)
Instead of a single `requirements.txt` file at the root,is better to use use a dedicated folder to separate dependencies by environment.

*   **`base.txt`**: Core libraries needed for the app to function (Django, DRF, Database drivers).
*   **`development.txt`**: Includes everything in `base.txt` via `-r base.txt` plus coding tools like `pytest` or `debug-toolbar`.
*   **`production.txt`**: Includes `base.txt` plus production-ready servers like `gunicorn`.

**Benefits:**
1.  **Security**: Prevents development tools or test runners from being installed on a live server.
2.  **Efficiency**: Production environment stays "lean" and fast to build.
3.  **Organization**: Makes it clear which package is used for what purpose.

---

## Pytest vs. Default Django Test Suite (unittest)
Django comes with a built-in testing framework based on Python's standard `unittest` library. However, the industry overwhelmingly prefers `pytest` (specifically `pytest-django`) for several reasons:

1.  **Less Boilerplate**: Django tests require you to create classes that inherit from `TestCase`. With `pytest`, you can just write simple functions (e.g., `def test_something():`) and use the `@pytest.mark.django_db` decorator.
2.  **Better Assertions**: Instead of remembering methods like `self.assertEqual(a, b)` or `self.assertTrue(x)`, Pytest allows you to use standard Python assertions (`assert a == b`). If an assertion fails, Pytest beautifully unpacks the variables to show you exactly *why* it failed.
3.  **Fixtures**: Pytest features a highly modular "fixture" system. It makes it much easier to reuse setup code (like creating a dummy user or a database instance) across hundreds of tests without building massive inheritance trees with `setUp()` and `tearDown()` methods.
4.  **Plugins System**: Pytest has a massive ecosystem of plugins (like `pytest-cov` for coverage, `pytest-mock` for mocking, and `pytest-django` itself) that make testing significantly faster and more powerful.
