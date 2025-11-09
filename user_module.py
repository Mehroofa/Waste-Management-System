from db import get_connect_to_postgre
from tabulate import tabulate
import datetime
import getpass  
import re       
# ---------------------------
# USER MENU
# ---------------------------
def user_menu():
    while True:
        print("\n--- USER MENU ---")
        print("1. Register")
        print("2. Login")
        print("3. Exit to Main Menu")

        choice = input("Enter your choice: ")

        if choice == '1':
            register_user()
        elif choice == '2':
            login_user()
        elif choice == '3':
            break
        else:
            print("Invalid choice! Try again.")


# ---------------------------
# REGISTER USER
# ---------------------------
def register_user():
    conn = get_connect_to_postgre()
    cur = conn.cursor()

    print("\n--- USER REGISTRATION ---")
    name = input("Enter your full name: ")
    email = input("Enter your email address: ")

    # Phone validation
    phone = input("Enter your 10-digit phone number: ")
    if not re.match(r'^\d{10}$', phone):
        print("❌ Invalid phone number! Must be exactly 10 digits.")
        return

    # Password input (hidden)
    password = getpass.getpass("Enter your password: ")
    confirm_password = getpass.getpass("Confirm your password: ")
    if password != confirm_password:
        print("❌ Passwords do not match!")
        return

    # Address validation
    address = input("Enter your address: ").strip()
    if len(address) < 10:
        print("❌ Invalid address! Please enter a detailed address.")
        return

    id_path = input("Enter the file path to your ID proof image: ").strip()

    try:
        cur.execute("""
            INSERT INTO users (name, email, password, phone, address, id_proof_path, verified)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
        """, (name, email, password, phone, address, id_path, False))
        conn.commit()
        print("✅ Registration successful! Wait for admin verification.")
    except Exception as e:
        print("❌ Error during registration:", e)
    finally:
        cur.close()
        conn.close()


# ---------------------------
# LOGIN USER
# ---------------------------
def login_user():
    conn = get_connect_to_postgre()
    cur = conn.cursor()

    email = input("Enter your email: ")
    password = getpass.getpass("Enter your password: ")

    try:
        cur.execute("SELECT user_id, password, verified FROM users WHERE email = %s", (email,))
        user = cur.fetchone()

        if user:
            user_id, db_password, verified = user
            if password != db_password:
                print("❌ Incorrect password!")
                return

            print("✅ Login successful!")
            user_dashboard(user_id)
        else:
            print("❌ No account found with that email.")
    except Exception as e:
        print("❌ Error during login:", e)
    finally:
        cur.close()
        conn.close()


# ---------------------------
# USER DASHBOARD
# ---------------------------
def user_dashboard(user_id):
    while True:
        print("\n--- USER DASHBOARD ---")
        print("1. Submit a Complaint")
        print("2. View My Complaints")
        print("3. Logout")

        choice = input("Enter your choice: ")

        if choice == '1':
            submit_complaint(user_id)
        elif choice == '2':
            view_complaints(user_id)
        elif choice == '3':
            print("Logging out...")
            break
        else:
            print("Invalid choice!")


# ---------------------------
# SUBMIT COMPLAINT
# ---------------------------
def submit_complaint(user_id):
    conn = get_connect_to_postgre()
    cur = conn.cursor()

    try:
        cur.execute("SELECT locality_id, locality_name FROM localities")
        localities = cur.fetchall()
        print("\nAvailable Localities:")
        print(tabulate(localities, headers=["Locality ID", "Locality Name"], tablefmt="grid"))
        locality_id = int(input("Enter your locality ID: "))

        cur.execute("SELECT waste_id, waste_name FROM waste_types")
        wastes = cur.fetchall()
        print("\nAvailable Waste Types:")
        print(tabulate(wastes, headers=["Waste ID", "Waste Type"], tablefmt="grid"))
        waste_id = int(input("Enter waste type ID: "))

        description = input("Enter complaint description: ")

        waste_image = input("Enter waste image file path (optional, press Enter to skip): ").strip()
        if waste_image == "":
            waste_image = None

        complaint_date = datetime.date.today()

        cur.execute("""
            INSERT INTO complaints (user_id, waste_id, locality_id, description, image_path, status, date)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
        """, (user_id, waste_id, locality_id, description, waste_image, 'pending', complaint_date))
        conn.commit()

        print("✅ Complaint submitted successfully!")
    except Exception as e:
        print("❌ Error submitting complaint:", e)
    finally:
        cur.close()
        conn.close()


# ---------------------------
# VIEW COMPLAINTS
# ---------------------------
def view_complaints(user_id):
    conn = get_connect_to_postgre()
    cur = conn.cursor()

    try:
        cur.execute("""
            SELECT c.complaint_id, w.waste_name, l.locality_name, c.status, c.date
            FROM complaints c
            JOIN waste_types w ON c.waste_id = w.waste_id
            JOIN localities l ON c.locality_id = l.locality_id
            WHERE c.user_id = %s
        """, (user_id,))
        complaints = cur.fetchall()

        if complaints:
            print("\nYour Complaints:")
            print(tabulate(complaints, headers=["Complaint ID", "Waste Type", "Locality", "Status", "Date"], tablefmt="grid"))
        else:
            print("No complaints found.")
    except Exception as e:
        print("❌ Error fetching complaints:", e)
    finally:
        cur.close()
        conn.close()
