import csv
from datetime import date, datetime
from pathlib import Path

from storage import load_data, save_data


class LaboratoryManager:

    def __init__(self):
        self.laboratories = load_data("laboratories")
        self.equipment = load_data("equipment")
        self.users = load_data("users")
        self.sessions = load_data("sessions")
        self.maintenance = load_data("maintenance")

    # ---------------- COMMON METHODS ----------------

    @staticmethod
    def next_id(records, prefix):
        numbers = []

        for record in records:
            record_id = record.get("id", "")

            if record_id.startswith(prefix):
                suffix = record_id[len(prefix):]

                if suffix.isdigit():
                    numbers.append(int(suffix))

        return f"{prefix}{max(numbers, default=0) + 1:04d}"

    @staticmethod
    def validate_text(value, field):
        value = str(value).strip()

        if not value:
            raise ValueError(f"{field} cannot be empty.")

        return value

    @staticmethod
    def validate_integer(value, field, minimum=0):
        try:
            number = int(value)
        except (ValueError, TypeError):
            raise ValueError(f"{field} must be a whole number.")

        if number < minimum:
            raise ValueError(
                f"{field} must be at least {minimum}."
            )

        return number

    @staticmethod
    def validate_date(value, field):
        try:
            return date.fromisoformat(value)
        except (ValueError, TypeError):
            raise ValueError(
                f"{field} must use YYYY-MM-DD format."
            )

    @staticmethod
    def validate_time(value, field):
        try:
            return datetime.strptime(value, "%H:%M").time()
        except (ValueError, TypeError):
            raise ValueError(
                f"{field} must use HH:MM format."
            )

    @staticmethod
    def find_record(records, record_id, label):
        record = next(
            (item for item in records if item["id"] == record_id),
            None
        )

        if record is None:
            raise ValueError(f"{label} not found.")

        return record

    def save(self, collection):
        records = {
            "laboratories": self.laboratories,
            "equipment": self.equipment,
            "users": self.users,
            "sessions": self.sessions,
            "maintenance": self.maintenance
        }

        save_data(collection, records[collection])

    # ---------------- LABORATORY MANAGEMENT ----------------

    def add_laboratory(self, name, department, room_number, capacity):
        name = self.validate_text(name, "Laboratory name")
        department = self.validate_text(department, "Department")
        room_number = self.validate_text(room_number, "Room number")
        capacity = self.validate_integer(capacity, "Capacity", 1)

        if any(
            lab["room_number"].lower() == room_number.lower()
            for lab in self.laboratories
        ):
            raise ValueError("This room number is already registered.")

        laboratory = {
            "id": self.next_id(self.laboratories, "LAB"),
            "name": name,
            "department": department,
            "room_number": room_number,
            "capacity": capacity,
            "active": True,
            "created_at": datetime.now().isoformat(timespec="seconds")
        }

        self.laboratories.append(laboratory)
        self.save("laboratories")

        return laboratory

    def get_laboratory(self, laboratory_id):
        return self.find_record(
            self.laboratories, laboratory_id, "Laboratory"
        )

    def get_laboratories(self, active_only=False):
        if active_only:
            return [
                lab for lab in self.laboratories if lab["active"]
            ]

        return self.laboratories

    def deactivate_laboratory(self, laboratory_id):
        laboratory = self.get_laboratory(laboratory_id)

        active_sessions = [
            session for session in self.sessions
            if session["laboratory_id"] == laboratory_id
            and session["status"] == "Active"
        ]

        if active_sessions:
            raise ValueError(
                "Cannot deactivate a laboratory with active sessions."
            )

        laboratory["active"] = False
        self.save("laboratories")

        return laboratory

    # ---------------- EQUIPMENT MANAGEMENT ----------------

    def add_equipment(
        self,
        laboratory_id,
        name,
        category,
        serial_number,
        quantity
    ):
        laboratory = self.get_laboratory(laboratory_id)

        if not laboratory["active"]:
            raise ValueError("Cannot add equipment to an inactive laboratory.")

        name = self.validate_text(name, "Equipment name")
        category = self.validate_text(category, "Category")
        serial_number = self.validate_text(
            serial_number, "Serial number"
        )
        quantity = self.validate_integer(quantity, "Quantity", 1)

        if any(
            item["serial_number"].lower() == serial_number.lower()
            for item in self.equipment
        ):
            raise ValueError("This serial number already exists.")

        equipment = {
            "id": self.next_id(self.equipment, "EQP"),
            "laboratory_id": laboratory_id,
            "name": name,
            "category": category,
            "serial_number": serial_number,
            "total_quantity": quantity,
            "available_quantity": quantity,
            "damaged_quantity": 0,
            "status": "Working",
            "created_at": datetime.now().isoformat(timespec="seconds")
        }

        self.equipment.append(equipment)
        self.save("equipment")

        return equipment

    def get_equipment(self, equipment_id):
        return self.find_record(
            self.equipment, equipment_id, "Equipment"
        )

    def get_all_equipment(self, laboratory_id=None):
        if laboratory_id:
            self.get_laboratory(laboratory_id)

            return [
                item for item in self.equipment
                if item["laboratory_id"] == laboratory_id
            ]

        return self.equipment

    def get_equipment_status(self, equipment_id):
        equipment = self.get_equipment(equipment_id)

        return {
            "total": equipment["total_quantity"],
            "available": equipment["available_quantity"],
            "damaged": equipment["damaged_quantity"],
            "in_use": (
                equipment["total_quantity"]
                - equipment["available_quantity"]
                - equipment["damaged_quantity"]
            )
        }

    # ---------------- USER MANAGEMENT ----------------

    def register_user(self, name, user_type, department, email):
        name = self.validate_text(name, "Name")
        user_type = self.validate_text(user_type, "User type").title()
        department = self.validate_text(department, "Department")
        email = self.validate_text(email, "Email").lower()

        if user_type not in ("Student", "Faculty"):
            raise ValueError("User type must be Student or Faculty.")

        if "@" not in email or "." not in email.split("@")[-1]:
            raise ValueError("Enter a valid email address.")

        if any(
            user["email"] == email for user in self.users
        ):
            raise ValueError("This email is already registered.")

        user = {
            "id": self.next_id(self.users, "USR"),
            "name": name,
            "user_type": user_type,
            "department": department,
            "email": email,
            "active": True,
            "created_at": datetime.now().isoformat(timespec="seconds")
        }

        self.users.append(user)
        self.save("users")

        return user

    def get_user(self, user_id):
        return self.find_record(self.users, user_id, "User")

    def get_users(self):
        return self.users

    # ---------------- LAB SESSION MANAGEMENT ----------------

    def start_session(
        self,
        laboratory_id,
        user_id,
        purpose,
        session_date,
        start_time,
        end_time,
        participant_count
    ):
        laboratory = self.get_laboratory(laboratory_id)
        user = self.get_user(user_id)

        if not laboratory["active"]:
            raise ValueError("Laboratory is inactive.")

        if not user["active"]:
            raise ValueError("User is inactive.")

        purpose = self.validate_text(purpose, "Session purpose")

        session_date = self.validate_date(
            session_date, "Session date"
        )

        start = self.validate_time(start_time, "Start time")
        end = self.validate_time(end_time, "End time")

        if end <= start:
            raise ValueError("End time must be after start time.")

        participant_count = self.validate_integer(
            participant_count, "Participant count", 1
        )

        if participant_count > laboratory["capacity"]:
            raise ValueError(
                f"Laboratory capacity is {laboratory['capacity']}."
            )

        for session in self.sessions:
            if (
                session["laboratory_id"] == laboratory_id
                and session["session_date"] == session_date.isoformat()
                and session["status"] == "Active"
            ):
                existing_start = self.validate_time(
                    session["start_time"], "Existing start time"
                )
                existing_end = self.validate_time(
                    session["end_time"], "Existing end time"
                )

                if start < existing_end and end > existing_start:
                    raise ValueError(
                        "This laboratory already has an overlapping session."
                    )

        session = {
            "id": self.next_id(self.sessions, "SES"),
            "laboratory_id": laboratory_id,
            "user_id": user_id,
            "purpose": purpose,
            "session_date": session_date.isoformat(),
            "start_time": start.strftime("%H:%M"),
            "end_time": end.strftime("%H:%M"),
            "participant_count": participant_count,
            "status": "Active",
            "created_at": datetime.now().isoformat(timespec="seconds"),
            "closed_at": None
        }

        self.sessions.append(session)
        self.save("sessions")

        return session

    def close_session(self, session_id):
        session = self.find_record(
            self.sessions, session_id, "Session"
        )

        if session["status"] != "Active":
            raise ValueError("This session is already closed.")

        session["status"] = "Completed"
        session["closed_at"] = datetime.now().isoformat(
            timespec="seconds"
        )

        self.save("sessions")

        return session

    def get_sessions(self, laboratory_id=None):
        if laboratory_id:
            self.get_laboratory(laboratory_id)

            return [
                session for session in self.sessions
                if session["laboratory_id"] == laboratory_id
            ]

        return self.sessions

    # ---------------- MAINTENANCE MANAGEMENT ----------------

    def report_damage(self, equipment_id, quantity, issue):
        equipment = self.get_equipment(equipment_id)

        quantity = self.validate_integer(
            quantity, "Damaged quantity", 1
        )
        issue = self.validate_text(issue, "Issue description")

        if quantity > equipment["available_quantity"]:
            raise ValueError(
                "Damaged quantity cannot exceed available quantity."
            )

        equipment["available_quantity"] -= quantity
        equipment["damaged_quantity"] += quantity

        if equipment["available_quantity"] == 0:
            equipment["status"] = "Needs Maintenance"
        else:
            equipment["status"] = "Partially Working"

        maintenance = {
            "id": self.next_id(self.maintenance, "MNT"),
            "equipment_id": equipment_id,
            "quantity": quantity,
            "issue": issue,
            "reported_date": date.today().isoformat(),
            "status": "Pending",
            "resolution": "",
            "resolved_date": None
        }

        self.maintenance.append(maintenance)

        self.save("equipment")
        self.save("maintenance")

        return maintenance

    def resolve_maintenance(
        self, maintenance_id, repaired_quantity, resolution
    ):
        maintenance = self.find_record(
            self.maintenance, maintenance_id, "Maintenance request"
        )

        if maintenance["status"] != "Pending":
            raise ValueError("This maintenance request is already resolved.")

        equipment = self.get_equipment(maintenance["equipment_id"])

        repaired_quantity = self.validate_integer(
            repaired_quantity, "Repaired quantity", 0
        )

        if repaired_quantity > maintenance["quantity"]:
            raise ValueError(
                "Repaired quantity cannot exceed reported quantity."
            )

        resolution = self.validate_text(resolution, "Resolution")

        equipment["damaged_quantity"] -= repaired_quantity
        equipment["available_quantity"] += repaired_quantity

        maintenance["status"] = (
            "Resolved"
            if repaired_quantity == maintenance["quantity"]
            else "Partially Resolved"
        )
        maintenance["resolution"] = resolution
        maintenance["repaired_quantity"] = repaired_quantity
        maintenance["resolved_date"] = date.today().isoformat()

        if equipment["damaged_quantity"] == 0:
            equipment["status"] = "Working"
        elif equipment["available_quantity"] == 0:
            equipment["status"] = "Needs Maintenance"
        else:
            equipment["status"] = "Partially Working"

        self.save("equipment")
        self.save("maintenance")

        return maintenance

    def get_maintenance(self, status=None):
        if status:
            return [
                item for item in self.maintenance
                if item["status"].lower() == status.lower()
            ]

        return self.maintenance

    # ---------------- REPORTS ----------------

    def dashboard(self):
        total_equipment = sum(
            item["total_quantity"] for item in self.equipment
        )

        available = sum(
            item["available_quantity"] for item in self.equipment
        )

        damaged = sum(
            item["damaged_quantity"] for item in self.equipment
        )

        in_use = total_equipment - available - damaged

        return {
            "total_laboratories": len(self.laboratories),
            "active_laboratories": sum(
                1 for lab in self.laboratories if lab["active"]
            ),
            "total_equipment_types": len(self.equipment),
            "total_equipment_units": total_equipment,
            "available_units": available,
            "damaged_units": damaged,
            "in_use_units": in_use,
            "total_users": len(self.users),
            "total_sessions": len(self.sessions),
            "active_sessions": sum(
                1 for session in self.sessions
                if session["status"] == "Active"
            ),
            "pending_maintenance": sum(
                1 for item in self.maintenance
                if item["status"] == "Pending"
            )
        }

    # ---------------- CSV EXPORT ----------------

    def export_equipment(self):
        export_dir = Path(__file__).resolve().parent / "exports"
        export_dir.mkdir(exist_ok=True)

        file_path = export_dir / "equipment_report.csv"

        fields = [
            "equipment_id",
            "laboratory",
            "equipment_name",
            "category",
            "serial_number",
            "total_quantity",
            "available_quantity",
            "damaged_quantity",
            "status"
        ]

        with file_path.open(
            "w", newline="", encoding="utf-8-sig"
        ) as file:
            writer = csv.DictWriter(file, fieldnames=fields)
            writer.writeheader()

            for equipment in self.equipment:
                laboratory = self.get_laboratory(
                    equipment["laboratory_id"]
                )

                writer.writerow({
                    "equipment_id": equipment["id"],
                    "laboratory": laboratory["name"],
                    "equipment_name": equipment["name"],
                    "category": equipment["category"],
                    "serial_number": equipment["serial_number"],
                    "total_quantity": equipment["total_quantity"],
                    "available_quantity": equipment["available_quantity"],
                    "damaged_quantity": equipment["damaged_quantity"],
                    "status": equipment["status"]
                })

        return file_path

    def export_maintenance(self):
        export_dir = Path(__file__).resolve().parent / "exports"
        export_dir.mkdir(exist_ok=True)

        file_path = export_dir / "maintenance_report.csv"

        fields = [
            "maintenance_id",
            "equipment_id",
            "equipment_name",
            "quantity",
            "issue",
            "reported_date",
            "status",
            "repaired_quantity",
            "resolution",
            "resolved_date"
        ]

        with file_path.open(
            "w", newline="", encoding="utf-8-sig"
        ) as file:
            writer = csv.DictWriter(file, fieldnames=fields)
            writer.writeheader()

            for item in self.maintenance:
                equipment = self.get_equipment(item["equipment_id"])

                writer.writerow({
                    "maintenance_id": item["id"],
                    "equipment_id": equipment["id"],
                    "equipment_name": equipment["name"],
                    "quantity": item["quantity"],
                    "issue": item["issue"],
                    "reported_date": item["reported_date"],
                    "status": item["status"],
                    "repaired_quantity": item.get(
                        "repaired_quantity", 0
                    ),
                    "resolution": item["resolution"],
                    "resolved_date": item["resolved_date"]
                })

        return file_path
