
from pymongo import MongoClient
from bson.objectid import ObjectId
from datetime import datetime, date, time


# ==========================================
# DATABASE CONNECTION
# ==========================================

client = MongoClient(
    "mongodb://localhost:27017/",
    serverSelectionTimeoutMS=5000
)

db = client["job_tracker"]

companies = db["companies"]
applications = db["applications"]


# ==========================================
# CONSTANTS
# ==========================================

STATUSES = [
    "Interested",
    "Preparing",
    "Applied",
    "Interview",
    "Rejected",
    "Accepted"
]

EXPIRABLE_STATUSES = [
    "Interested",
    "Preparing",
    "Applied"
]


# ==========================================
# HELPER FUNCTIONS
# ==========================================

def get_date(prompt, default=None):
    """Get a date from the user in YYYY-MM-DD format."""

    while True:
        value = input(prompt).strip()

        if value == "" and default is not None:
            return default

        try:
            return datetime.strptime(value, "%Y-%m-%d")

        except ValueError:
            print("Invalid date. Please use YYYY-MM-DD.")


def format_date(value):
    """Format a date safely, including missing dates."""

    if value is None:
        return "Not provided"

    if isinstance(value, (datetime, date)):
        return value.strftime("%Y-%m-%d")

    return str(value)


def get_object_id(prompt):
    """Convert user input into a MongoDB ObjectId."""

    value = input(prompt).strip()

    try:
        return ObjectId(value)

    except Exception:
        print("Invalid ID format.")
        return None


def choose_status():
    """Let the user select an application status."""

    print("\nAvailable statuses:")

    for number, status in enumerate(STATUSES, start=1):
        print(f"{number}. {status}")

    while True:
        choice = input("Select status: ").strip()

        if choice.isdigit():
            number = int(choice)

            if 1 <= number <= len(STATUSES):
                return STATUSES[number - 1]

        print("Invalid choice. Please try again.")


def choose_company():
    """Display companies and let the user select one."""

    print("\n===== AVAILABLE COMPANIES =====")

    company_list = list(
        companies.find().sort("company_name", 1)
    )

    if not company_list:
        print("No companies found. Please add a company first.")
        return None

    for company in company_list:
        print("\nCompany:", company["company_name"])
        print("ID:", company["_id"])
        print("---------------------------")

    company_id = get_object_id("\nEnter company ID: ")

    if company_id is None:
        return None

    company = companies.find_one({"_id": company_id})

    if company is None:
        print("Company not found!")
        return None

    return company


def find_application():
    """Find an application using its ID."""

    application_id = get_object_id(
        "Enter application ID: "
    )

    if application_id is None:
        return None

    application = applications.find_one(
        {"_id": application_id}
    )

    if application is None:
        print("Application not found!")
        return None

    return application


# ==========================================
# AUTOMATIC APPLICATION EXPIRATION
# ==========================================

def update_expired_applications():
    """
    Change overdue applications to Expired.

    Only Interested, Preparing and Applied applications
    are automatically expired.
    """

    today_start = datetime.combine(date.today(), time.min)

    result = applications.update_many(
        {
            "deadline": {"$lt": today_start},
            "status": {"$in": EXPIRABLE_STATUSES}
        },
        {
            "$set": {"status": "Expired"}
        }
    )

    if result.modified_count > 0:
        print(
            "\nAutomatically expired applications:",
            result.modified_count
        )


# ==========================================
# COMPANY MANAGEMENT
# ==========================================

# CREATE: Add a company

def add_company():
    print("\n===== ADD A NEW COMPANY =====")

    company_name = input("Enter company name: ").strip()

    if not company_name:
        print("Company name is required.")
        return

    if companies.find_one(
        {"company_name": company_name}
    ):
        print("This company already exists!")
        return

    website = input("Enter website: ").strip()
    email = input("Enter company email: ").strip()
    phone = input("Enter company phone: ").strip()

    company = {
        "company_name": company_name,
        "website": website,
        "email": email,
        "phone": phone
    }

    result = companies.insert_one(company)

    print("\nCompany added successfully!")
    print("New company ID:", result.inserted_id)


# READ: Display all companies

def view_companies():
    print("\n===== ALL COMPANIES =====")

    company_list = list(
        companies.find().sort("company_name", 1)
    )

    if not company_list:
        print("No companies found.")
        return

    for company in company_list:
        print("\nCompany ID:", company["_id"])
        print("Company name:", company["company_name"])
        print("Website:", company.get("website", ""))
        print("Email:", company.get("email", ""))
        print("Phone:", company.get("phone", ""))
        print("---------------------------")


# UPDATE: Modify a company

def update_company():
    print("\n===== UPDATE A COMPANY =====")

    company_id = get_object_id("Enter company ID: ")

    if company_id is None:
        return

    company = companies.find_one({"_id": company_id})

    if company is None:
        print("Company not found!")
        return

    print("\nLeave a field empty to keep its current value.")

    new_name = input(
        f"Company name [{company['company_name']}]: "
    ).strip()

    new_website = input(
        f"Website [{company.get('website', '')}]: "
    ).strip()

    new_email = input(
        f"Email [{company.get('email', '')}]: "
    ).strip()

    new_phone = input(
        f"Phone [{company.get('phone', '')}]: "
    ).strip()

    updates = {}

    if new_name:
        updates["company_name"] = new_name

    if new_website:
        updates["website"] = new_website

    if new_email:
        updates["email"] = new_email

    if new_phone:
        updates["phone"] = new_phone

    if not updates:
        print("No changes were made.")
        return

    result = companies.update_one(
        {"_id": company_id},
        {"$set": updates}
    )

    if result.modified_count > 0:
        print("Company updated successfully!")
    else:
        print("No changes were made.")


# DELETE: Remove a company

def delete_company():
    print("\n===== DELETE A COMPANY =====")

    company_id = get_object_id("Enter company ID: ")

    if company_id is None:
        return

    company = companies.find_one({"_id": company_id})

    if company is None:
        print("Company not found!")
        return

    # Check whether the company has applications

    application_count = applications.count_documents(
        {"company_id": company_id}
    )

    if application_count > 0:
        print("Cannot delete this company!")
        print(
            "This company has",
            application_count,
            "application(s)."
        )
        return

    result = companies.delete_one(
        {"_id": company_id}
    )

    if result.deleted_count > 0:
        print("Company deleted successfully!")


# ==========================================
# APPLICATION MANAGEMENT
# ==========================================

# CREATE: Add a job application

def add_application():
    print("\n===== ADD A NEW APPLICATION =====")

    job_title = input("Enter job title: ").strip()

    if not job_title:
        print("Job title is required.")
        return

    company = choose_company()

    if company is None:
        return

    status = choose_status()

    application_date = get_date(
        "Enter application date (YYYY-MM-DD), "
        "or press Enter for today: ",
        datetime.combine(date.today(), time.min)
    )

    deadline = get_date(
        "Enter deadline (YYYY-MM-DD): "
    )

    print("\n===== CONTACT PERSON =====")

    contact_name = input("Enter contact person name: ").strip()
    contact_email = input("Enter contact email: ").strip()

    application = {
        "job_title": job_title,
        "company_id": company["_id"],
        "status": status,
        "application_date": application_date,
        "deadline": deadline,
        "contact": {
            "name": contact_name,
            "email": contact_email
        }
    }

    result = applications.insert_one(application)

    print("\nApplication added successfully!")
    print("Company:", company["company_name"])
    print("Application ID:", result.inserted_id)

    update_expired_applications()


# READ: Display all applications

def view_applications():
    print("\n===== ALL JOB APPLICATIONS =====")

    update_expired_applications()

    application_list = list(
        applications.find().sort("application_date", -1)
    )

    if not application_list:
        print("No applications found.")
        return

    for application in application_list:

        company = companies.find_one(
            {"_id": application.get("company_id")}
        )

        if company:
            company_name = company["company_name"]
        else:
            company_name = "Unknown company"

        contact = application.get("contact") or {}

        print("\nApplication ID:", application["_id"])
        print("Job title:", application.get("job_title", ""))
        print("Company:", company_name)
        print("Status:", application.get("status", ""))

        # Safely display dates, even if they are missing
        print(
            "Application date:",
            format_date(application.get("application_date"))
        )

        print(
            "Deadline:",
            format_date(application.get("deadline"))
        )

        print("Contact name:", contact.get("name", ""))
        print("Contact email:", contact.get("email", ""))

        print("---------------------------")


# UPDATE: Modify an application

def update_application():
    print("\n===== UPDATE AN APPLICATION =====")

    application = find_application()

    if application is None:
        return

    print("\nLeave a field empty to keep its current value.")

    new_title = input(
        f"Job title [{application.get('job_title', '')}]: "
    ).strip()

    print("\nCurrent status:", application.get("status", ""))

    change_status = input(
        "Change status? (yes/no): "
    ).strip().lower()

    new_status = application.get("status", "Interested")

    if change_status == "yes":
        new_status = choose_status()

    # Safely handle a missing application date

    current_date = format_date(
        application.get("application_date")
    )

    new_date_input = input(
        f"Application date [{current_date}]: "
    ).strip()

    if new_date_input:
        try:
            new_date = datetime.strptime(
                new_date_input, "%Y-%m-%d"
            )
        except ValueError:
            print("Invalid application date.")
            return
    else:
        new_date = application.get("application_date")

    # Safely handle a missing deadline

    current_deadline = format_date(
        application.get("deadline")
    )

    new_deadline_input = input(
        f"Deadline [{current_deadline}]: "
    ).strip()

    if new_deadline_input:
        try:
            new_deadline = datetime.strptime(
                new_deadline_input, "%Y-%m-%d"
            )
        except ValueError:
            print("Invalid deadline.")
            return
    else:
        new_deadline = application.get("deadline")

    contact = application.get("contact") or {}

    new_contact_name = input(
        f"Contact name [{contact.get('name', '')}]: "
    ).strip()

    new_contact_email = input(
        f"Contact email [{contact.get('email', '')}]: "
    ).strip()

    updates = {
        "status": new_status,
        "application_date": new_date,
        "deadline": new_deadline
    }

    if new_title:
        updates["job_title"] = new_title

    updated_contact = {
        "name": new_contact_name or contact.get("name", ""),
        "email": new_contact_email or contact.get("email", "")
    }

    updates["contact"] = updated_contact

    change_company = input(
        "\nChange company? (yes/no): "
    ).strip().lower()

    if change_company == "yes":
        company = choose_company()

        if company is None:
            return

        updates["company_id"] = company["_id"]

    result = applications.update_one(
        {"_id": application["_id"]},
        {"$set": updates}
    )

    update_expired_applications()

    if result.modified_count > 0:
        print("Application updated successfully!")
    else:
        print("No changes were made.")


# DELETE: Remove an application

def delete_application():
    print("\n===== DELETE AN APPLICATION =====")

    application = find_application()

    if application is None:
        return

    result = applications.delete_one(
        {"_id": application["_id"]}
    )

    if result.deleted_count > 0:
        print("Application deleted successfully!")


# ==========================================
# MAIN MENU
# ==========================================

def show_menu():
    print("\n===================================")
    print("     JOB APPLICATION TRACKER")
    print("===================================")

    print("\nCOMPANY MANAGEMENT")
    print("1. Add a company")
    print("2. View all companies")
    print("3. Update a company")
    print("4. Delete a company")

    print("\nAPPLICATION MANAGEMENT")
    print("5. Add a job application")
    print("6. View all applications")
    print("7. Update an application")
    print("8. Delete an application")

    print("\n9. Exit")


# ==========================================
# MAIN PROGRAM
# ==========================================

try:
    # Test the database connection

    client.admin.command("ping")

    print("Connected to MongoDB successfully!")

    # Check expired applications when the program starts

    update_expired_applications()

    while True:

        show_menu()

        choice = input("\nEnter your choice: ").strip()

        if choice == "1":
            add_company()

        elif choice == "2":
            view_companies()

        elif choice == "3":
            update_company()

        elif choice == "4":
            delete_company()

        elif choice == "5":
            add_application()

        elif choice == "6":
            view_applications()

        elif choice == "7":
            update_application()

        elif choice == "8":
            delete_application()

        elif choice == "9":
            print("\nThank you for using Job Application Tracker!")
            break

        else:
            print("Invalid choice! Please select 1–9.")

except Exception as e:
    print("\nDatabase connection or application error:", e)

finally:
    client.close()
    print("MongoDB connection closed.")
