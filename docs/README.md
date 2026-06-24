# Northbridge Accommodation System

PyQt6 desktop application for student accommodation staff.

## Run

Install dependencies:

```powershell
pip install -r requirements.txt
```

Start the app:

```powershell
python main.py
```

## Data

The app loads:

- `students.csv`
- `rooms.csv`
- `halls.csv`
- `tenancies.csv`

New allocations are kept in the current app session until saved with **Save CSV**.
The reset button restores the original tenancy data from `tenancies.csv`.

## Menu

The application opens on a centered main menu with four options:

- `1. Enter a new student`
- `2. Search for room`
- `3. Allocate room`
- `4. Show availability`

Options 1, 2, and 3 open the allocation workspace because those tasks depend on
the same information: student details, room preferences, search results, and the
selected room. Option 4 opens vacancies and accommodation income.

Press `0` on the main menu to exit, or use **Back to Main Menu** from a workspace
screen.
