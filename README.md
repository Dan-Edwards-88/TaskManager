# Task Manager

This is a simple command-line task manager application built in Python.  
It demonstrates modular programming, object-oriented design, and file-based persistence.

---

## Features

- User login, logout, and registration
- Role-based access control (Admin vs User)
- Add, update, complete, and delete tasks
- Tasks flagged if overdue
- Generate reports (user overview and task overview)
- View reports in a formatted table
- Clean separation of modules:
  - `file_handler.py` → safe file I/O wrapper
  - `session_handler.py` → user authentication and session state
  - `task_manager.py` → task objects and task management
  - `reports.py` → reporting logic
  - `menu.py` → menu building and loop control
  - `utilities.py` → input parsing, validation, and console formatting
  - `main.py` → entry point and application loop

---

## Requirements

- Python 3.10+
- Dependencies listed in `requirements.txt`

Install with:

```bash
pip install -r requirements.txt
```

---

## How to Run

From the project root:

```bash
python main.py
```

When first run:

- If `user.txt` is missing, an **Admin** account will be created automatically:  
  **Username:** `Admin`  
  **Password:** `admin`

Files created in the `storage/` folder:

- `user.txt` → registered users
- `tasks.txt` → stored tasks
- `user_overview.txt` and `task_overview.txt` → generated reports

---

## Usage

1. Login with Admin or a registered user.
2. Menu options are filtered by access level.
   - Admin can register new users, delete tasks, build/view reports.
   - Normal users can view, add, and complete tasks.
3. Reports are displayed in tables and written to files.

---

## Example Menu

```
============================================
Welcome Admin!
Please select an option from the menu below:
============================================
va: View All Tasks
a: Add Task
r: Register User
vm: View My Tasks
vc: View Completed Tasks
del: Delete Task
rep: Build Reports
vr: View Reports
l: Logout
e: Exit
```

---

## Notes

- Input is validated using helper functions in `utilities.py`.
- Dates must be in the format **dd MMM YYYY** (e.g. `25 Aug 2025`).
- Past dates are not accepted for new tasks.
- All file operations are handled through `FileHandler` for consistency.

---

## Author

Dan Edwards - Assignment submission for **M06T03 - OOP - Modules**.
