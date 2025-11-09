from db import get_connect_to_postgre
from tabulate import tabulate
import getpass

# ---------------------------
# COLLECTOR MENU
# ---------------------------
def collector_menu():
    while True:
        print("\n--- COLLECTOR MENU ---")
        print("1. Login")
        print("2. Exit to Main Menu")

        choice = input("Enter your choice: ")

        if choice == '1':
            collector_login()
        elif choice == '2':
            break
        else:
            print("Invalid choice! Try again.")


# ---------------------------
# COLLECTOR LOGIN
# ---------------------------
def collector_login():
    conn = get_connect_to_postgre()
    cur = conn.cursor()

    print("\n--- Collector Login ---")
    email = input("Enter your email: ")
    password = getpass.getpass("Enter password: ")

    try:
        cur.execute("SELECT collector_id, name, org_id FROM collectors WHERE email=%s AND password=%s", (email, password))
        data = cur.fetchone()

        if data:
            print(f"\n✅ Welcome {data[1]} (Collector ID: {data[0]})")
            collector_dashboard(data[0], data[2])
        else:
            print("❌ Invalid credentials!")
    except Exception as e:
        print("❌ Error during login:", e)
    finally:
        conn.close()


# ---------------------------
# COLLECTOR DASHBOARD
# ---------------------------
def collector_dashboard(collector_id, org_id):
    while True:
        print("\n--- COLLECTOR DASHBOARD ---")
        print("1. View Assigned Requests")
        print("2. Update Request Status")
        print("3. View Complaints in My Locality")
        print("4. Logout")

        choice = input("Enter your choice: ")

        if choice == '1':
            view_assigned_requests(collector_id)
        elif choice == '2':
            update_request_status(collector_id)
        elif choice == '3':
            view_complaints_locality(collector_id)
        elif choice == '4':
            print("Logging out...")
            break
        else:
            print("Invalid choice!")


# ---------------------------
# VIEW ASSIGNED REQUESTS
# ---------------------------
def view_assigned_requests(collector_id):
    conn = get_connect_to_postgre()
    cur = conn.cursor()

    try:
        cur.execute("""
        SELECT r.request_id, u.name AS user_name, w.waste_name, l.locality_name, r.status
        FROM collection_request r
        JOIN complaints c ON r.complaint_id = c.complaint_id
        JOIN users u ON c.user_id = u.user_id
        JOIN waste_types w ON c.waste_id = w.waste_id
        JOIN localities l ON c.locality_id = l.locality_id
        WHERE r.collector_id = %s
        """, (collector_id,))
        data = cur.fetchall()

        if data:
            print("\nAssigned Collection Requests:")
            print(tabulate(data, headers=["Request ID", "User", "Waste Type", "Locality", "Status"], tablefmt="grid"))
        else:
            print("No requests assigned.")
    except Exception as e:
        print("❌ Error viewing requests:", e)
    finally:
        conn.close()


# ---------------------------
# UPDATE REQUEST STATUS
# ---------------------------
def update_request_status(collector_id):
    conn = get_connect_to_postgre()
    cur = conn.cursor()

    try:
        rid = input("Enter Request ID: ")
        status = input("Enter new status (pending / resolved / completed): ").lower()

        cur.execute("""
            UPDATE collection_request
            SET status=%s
            WHERE request_id=%s AND collector_id=%s
        """, (status, rid, collector_id))
        conn.commit()

        print("✅ Request status updated successfully.")
    except Exception as e:
        print("❌ Error updating status:", e)
    finally:
        conn.close()


# ---------------------------
# VIEW COMPLAINTS IN LOCALITY
# ---------------------------
def view_complaints_locality(collector_id):
    conn = get_connect_to_postgre()
    cur = conn.cursor()

    try:
        cur.execute("""
            SELECT l.locality_id
            FROM collectors c
            JOIN localities l ON c.locality_id = l.locality_id
            WHERE c.collector_id = %s
        """, (collector_id,))
        loc = cur.fetchone()

        if not loc:
            print("⚠️ No locality assigned to you.")
            return

        cur.execute("""
            SELECT c.user_id, u.name, c.status, c.created_at
            FROM complaints c
            JOIN users u ON c.user_id = u.user_id
            WHERE c.locality_id = %s
        """, (loc[0],))
        data = cur.fetchall()

        if data:
            print("\nComplaints in Your Locality:")
            print(tabulate(data, headers=["Complaint ID", "User", "Status"], tablefmt="grid"))
        else:
            print("No complaints found in your locality.")
    except Exception as e:
        print("❌ Error fetching complaints:", e)
    finally:
        conn.close()
