"""Пример WSGI-файла для PythonAnywhere.

В файле /var/www/<username>_pythonanywhere_com_wsgi.py замените <username>
на свой логин PythonAnywhere и вставьте этот код.
"""

import sys

project_home = "/home/<username>/flask-lab2/app"

if project_home not in sys.path:
    sys.path.insert(0, project_home)

from app import app as application  # noqa: E402
