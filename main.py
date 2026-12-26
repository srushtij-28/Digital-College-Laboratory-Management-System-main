from storage import initialize_storage
from laboratory_manager import LaboratoryManager


def line():
    print("=" * 65)


def pause():
    input("\nPress Enter to continue...")


def show_laboratories(manager):
    records = manager.get_laboratories()

    if not records:
        print("No laboratories found.")
        return

    line()
    print("COLLEGE LABORATORIES")
    line()

    for lab in records:
        print(f"ID: {lab['id']}")
        print(f"Name: {lab['name']}")
        print(f"Department: {lab['department']}")
        print(f"Room: {lab['room_number']}")
        print(f"Capacity: {lab['capacity']}")
        print(f"Active: {lab['active']}")
        line()


def show_equipment(manager):
    records = manager.get_all_equipment()

    if not records:
        print("No equipment registered.")
        return

    line()
    print("LABORATORY EQUIPMENT")
    line()

    for item in records:
        lab = manager.get_laboratory(item["laboratory_id"])

        print(f"Equipment ID: {item['id']}")
        print(f"Name: {item['name']}")
        print(f"Laboratory: {lab['name']}")
        print(f"Category: {item['category']}")
        print(f"Serial Number: {item['serial_number']}")
        print(f"Total Quantity: {item['total_quantity']}")
        print(f"Available: {item['available_quantity']}")
        print(f"Damaged: {item['damaged_quantity']}")
        print(f"Status: {item['status']}")
        line()


def show_users(manager):
    records = manager.get_users()

    if not records:
        print("No users registered.")
        return

    line()
    print("REGISTERED USERS")
    line()

    for user in records:
        print(f"ID: {user['id']}")
        print(f"Name: {user['name']}")
        print(f"Type: {user['user_type']}")
        print(f"Department: {user['department']}")
        print(f"Email: {user['email']}")
        print(f"Active: {user['active']}")
        line()


def show_sessions(manager):
    records = manager.get_sessions()

    if not records:
        print("No laboratory sessions found.")
        return

    line()
    print("LABORATORY SESSIONS")
    line()

    for session in records:
        lab = manager.get_laboratory(session["laboratory_id"])
        user = manager.get_user(session["user_id"])

        print(f"Session ID: {session['id']}")
        print(f"Laboratory: {lab['name']}")
        print(f"Booked By: {user['name']}")
        print(f"Purpose: {session['purpose']}")
        print(f"Date: {session['session_date']}")
        print(
            f"Time: {session['start_time']} - "
            f"{session['end_time']}"
        )
        print(f"Participants: {session['participant_count']}")
        print(f"Status: {session['status']}")
        line()


def show_maintenance(manager):
    records = manager.get_maintenance()

    if not records:
        print("No maintenance records found.")
        return

    line()
    print("MAINTENANCE RECORDS")
    line()

    for item in records:
        equipment = manager.get_equipment(item["equipment_id"])

        print(f"Request ID: {item['id']}")
        print(f"Equipment: {equipment['name']}")
        print(f"Quantity: {item['quantity']}")
        print(f"Issue: {item['issue']}")
        print(f"Reported Date: {item['reported_date']}")
        print(f"Status: {item['status']}")
        print(f"Repaired Quantity: {item.get('repaired_quantity', 0)}")
        print(f"Resolution: {item['resolution'] or 'Not resolved'}")
        line()


def add_laboratory_menu(manager):
    print("\nREGISTER LABORATORY")

    lab = manager.add_laboratory(
        input("Laboratory name: "),
        input("Department: "),
        input("Room number: "),
        input("Student capacity: ")
    )

    print(f"\nLaboratory created successfully: {lab['id']}")


def add_equipment_menu(manager):
    print("\nADD LABORATORY EQUIPMENT")

    show_laboratories(manager)

    equipment = manager.add_equipment(
        input("Laboratory ID: ").strip(),
        input("Equipment name: "),
        input("Category: "),
        input("Serial number: "),
        input("Quantity: ")
    )

    print(f"\nEquipment added successfully: {equipment['id']}")


def register_user_menu(manager):
    print("\nREGISTER STUDENT OR FACULTY")

    user = manager.register_user(
        input("Name: "),
        input("User type (Student/Faculty): "),
        input("Department: "),
        input("Email: ")
    )

    print(f"\nUser registered successfully: {user['id']}")


def start_session_menu(manager):
    print("\nBOOK LABORATORY SESSION")

    show_laboratories(manager)
    show_users(manager)

    session = manager.start_session(
        input("Laboratory ID: ").strip(),
        input("User ID: ").strip(),
        input("Session purpose: "),
        input("Date (YYYY-MM-DD): "),
        input("Start time (HH:MM): "),
        input("End time (HH:MM): "),
        input("Number of participants: ")
    )

    print(f"\nSession created successfully: {session['id']}")


def close_session_menu(manager):
    show_sessions(manager)

    session_id = input("Enter session ID to close: ").strip()

    session = manager.close_session(session_id)

    print(f"\nSession {session['id']} completed successfully.")


def report_damage_menu(manager):
    show_equipment(manager)

    maintenance = manager.report_damage(
        input("Equipment ID: ").strip(),
        input("Number of damaged units: "),
        input("Describe the problem: ")
    )

    print(
        f"\nMaintenance request created: {maintenance['id']}"
    )


def resolve_maintenance_menu(manager):
    show_maintenance(manager)

    maintenance_id = input("Maintenance request ID: ").strip()

    maintenance = manager.resolve_maintenance(
        maintenance_id,
        input("Number of repaired units: "),
        input("Resolution details: ")
    )

    print(
        f"\nMaintenance request updated: {maintenance['id']}"
    )
    print(f"Status: {maintenance['status']}")


def equipment_status_menu(manager):
    equipment_id = input("Enter equipment ID: ").strip()
    status = manager.get_equipment_status(equipment_id)

    line()
    print("EQUIPMENT AVAILABILITY")
    line()

    print(f"Total Units: {status['total']}")
    print(f"Available Units: {status['available']}")
    print(f"Damaged Units: {status['damaged']}")
    print(f"Units in Use: {status['in_use']}")
    line()


def dashboard_menu(manager):
    report = manager.dashboard()

    line()
    print("LABORATORY MANAGEMENT DASHBOARD")
    line()

    for key, value in report.items():
        print(f"{key.replace('_', ' ').title()}: {value}")

    line()


def export_equipment_menu(manager):
    path = manager.export_equipment()
    print(f"\nEquipment report exported:\n{path}")


def export_maintenance_menu(manager):
    path = manager.export_maintenance()
    print(f"\nMaintenance report exported:\n{path}")


def deactivate_lab_menu(manager):
    show_laboratories(manager)

    laboratory_id = input("Laboratory ID: ").strip()

    lab = manager.deactivate_laboratory(laboratory_id)

    print(f"\n{lab['name']} has been deactivated.")


def main():
    initialize_storage()
    manager = LaboratoryManager()

    menu = {
        "1": ("Register Laboratory", lambda: add_laboratory_menu(manager)),
        "2": ("View Laboratories", lambda: show_laboratories(manager)),
        "3": ("Add Equipment", lambda: add_equipment_menu(manager)),
        "4": ("View Equipment", lambda: show_equipment(manager)),
        "5": ("Register Student/Faculty", lambda: register_user_menu(manager)),
        "6": ("View Users", lambda: show_users(manager)),
        "7": ("Book Laboratory Session", lambda: start_session_menu(manager)),
        "8": ("View Laboratory Sessions", lambda: show_sessions(manager)),
        "9": ("Close Laboratory Session", lambda: close_session_menu(manager)),
        "10": ("Report Equipment Damage", lambda: report_damage_menu(manager)),
        "11": ("View Maintenance Records", lambda: show_maintenance(manager)),
        "12": ("Resolve Maintenance Request", lambda: resolve_maintenance_menu(manager)),
        "13": ("Check Equipment Availability", lambda: equipment_status_menu(manager)),
        "14": ("Dashboard Report", lambda: dashboard_menu(manager)),
        "15": ("Export Equipment CSV", lambda: export_equipment_menu(manager)),
        "16": ("Export Maintenance CSV", lambda: export_maintenance_menu(manager)),
        "17": ("Deactivate Laboratory", lambda: deactivate_lab_menu(manager))
    }

    while True:
        print("\n")
        line()
        print(" DIGITAL COLLEGE LABORATORY MANAGEMENT SYSTEM")
        line()

        for number, (label, _) in menu.items():
            print(f"{number}. {label}")

        print("0. Exit")
        line()

        choice = input("Enter your choice: ").strip()

        if choice == "0":
            print("Thank you for using the system.")
            break

        selected = menu.get(choice)

        if selected is None:
            print("Invalid menu option.")
            pause()
            continue

        try:
            selected[1]()
        except ValueError as error:
            print(f"\nError: {error}")
        except OSError as error:
            print(f"\nFile operation error: {error}")

        pause()


if __name__ == "__main__":
    main()
