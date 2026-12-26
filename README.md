# Digital College Laboratory Management System

## Project Overview

The Digital College Laboratory Management System is a Python-based
application designed to manage college laboratories, equipment,
student and faculty registrations, laboratory sessions, and
equipment maintenance.

It provides a centralized way to organize laboratory resources
and monitor equipment conditions.

## Technologies Used

- Python
- JSON
- CSV
- Object-Oriented Programming
- File Handling
- Date and Time Handling

## Features

1. Laboratory Registration
2. Laboratory Management
3. Equipment Registration
4. Equipment Availability Tracking
5. Student and Faculty Registration
6. Laboratory Session Booking
7. Session Scheduling Conflict Prevention
8. Equipment Damage Reporting
9. Maintenance Request Management
10. Partial Equipment Repair Tracking
11. Dashboard Reports
12. CSV Export

## Project Structure

Day427_Laboratory_Management/
- data/
  - laboratories.json
  - equipment.json
  - users.json
  - sessions.json
  - maintenance.json
- exports/
  - .gitkeep
- storage.py
- laboratory_manager.py
- main.py
- requirements.txt
- .gitignore
- README.md

## Installation

### Step 1: Install Python

Install Python 3.10 or above.

### Step 2: Clone the repository

git clone YOUR_REPOSITORY_URL

### Step 3: Open the project directory

cd Laboratory_Management

### Step 4: Create a virtual environment (optional)

python -m venv venv

Activate it:

Windows:
venv\Scripts\activate

Linux/Mac:
source venv/bin/activate

### Step 5: Run the application

python main.py

No external packages are required.

## Application Workflow

1. Register a laboratory.
2. Add laboratory equipment.
3. Register students and faculty members.
4. Book a laboratory session.
5. View laboratory session details.
6. Report damaged equipment.
7. Create maintenance requests.
8. Update repair progress.
9. Check equipment availability.
10. Generate dashboard reports.
11. Export equipment and maintenance records.

## Example

Laboratory:
- Name: Computer Laboratory
- Department: Computer Engineering
- Room: C-101
- Capacity: 40

Equipment:
- Name: Desktop Computer
- Category: Computer
- Serial Number: PC001
- Quantity: 30

If two computers are damaged, the system updates the available
quantity and creates a maintenance request.

After repairs, the repaired quantity is returned to the available
equipment count.

## Data Storage

The application uses JSON files for storing records.

CSV reports are generated inside the exports folder.

Local JSON records and generated CSV reports are excluded from Git.

## Future Improvements

- Django web application
- MySQL database integration
- Administrator and faculty login
- Equipment checkout and return tracking
- QR code equipment identification
- Laboratory attendance management
- Maintenance reminders
- PDF report generation
- Graphical dashboard
- Email notifications

## Learning Outcomes

This project demonstrates:

- Python classes and objects
- CRUD operations
- JSON file handling
- Data validation
- List and dictionary operations
- CSV report generation
- Date and time validation
- Scheduling conflict detection
- Inventory tracking
- Maintenance workflow management

