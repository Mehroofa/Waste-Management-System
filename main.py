# main.py
from user_module import user_menu
from collector_module import collector_menu
from admin_module import admin_menu

def main_menu():
    while True:
        print("\n==============================")
        print("   WASTE MANAGEMENT SYSTEM")
        print("==============================")
        print("1. User")
        print("2. Collector")
        print("3. Admin")
        print("4. Exit")
        print("==============================")

        choice = input("Enter your choice: ")

        if choice == '1':
            user_menu()
        elif choice == '2':
            collector_menu()
        elif choice == '3':
            admin_menu()
        elif choice == '4':
            print("Thankyou for opting the system !")
            break
        else:
            print("❌ Invalid choice!")


if __name__ == "__main__":
    main_menu()
