import threading
import time
import random
import logging
import tkinter as tk
from tkinter import messagebox

# Configure Logging
logging.basicConfig(
    filename="bank_transactions.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

class BankAccount:
    def __init__(self, balance=1000):
        self.balance = balance
        self.lock = threading.Lock()  # Ensure thread safety

    def deposit(self, amount, customer_name):
        with self.lock:
            logging.info(f"{customer_name} is depositing {amount}")
            time.sleep(random.uniform(0.1, 0.5))  # Simulate processing time
            self.balance += amount
            logging.info(f"Deposit successful. New balance: {self.balance}")
            return f"{customer_name} deposited {amount}. New Balance: {self.balance}"

    def withdraw(self, amount, customer_name):
        with self.lock:
            if self.balance >= amount:
                logging.info(f"{customer_name} is withdrawing {amount}")
                time.sleep(random.uniform(0.1, 0.5))  # Simulate processing time
                self.balance -= amount
                logging.info(f"Withdrawal successful. New balance: {self.balance}")
                return f"{customer_name} withdrew {amount}. New Balance: {self.balance}"
            else:
                logging.warning(f"{customer_name} tried to withdraw {amount} but insufficient funds.")
                return f"{customer_name} attempted to withdraw {amount}, but insufficient balance!"

class BankApp:
    def __init__(self, root, account):
        self.root = root
        self.account = account
        self.root.title("Bank System")
        self.root.geometry("400x300")
        self.root.configure(bg="#f4f4f4")

        # UI Elements
        self.balance_label = tk.Label(root, text=f"Balance: {self.account.balance}", font=("Arial", 14, "bold"), bg="#f4f4f4")
        self.balance_label.pack(pady=10)

        self.amount_label = tk.Label(root, text="Enter Amount:", font=("Arial", 12), bg="#f4f4f4")
        self.amount_label.pack()

        self.amount_entry = tk.Entry(root, font=("Arial", 12))
        self.amount_entry.pack(pady=5)

        self.customer_label = tk.Label(root, text="Enter Customer Name:", font=("Arial", 12), bg="#f4f4f4")
        self.customer_label.pack()

        self.customer_entry = tk.Entry(root, font=("Arial", 12))
        self.customer_entry.pack(pady=5)

        self.deposit_button = tk.Button(root, text="Deposit", command=self.deposit, bg="#4CAF50", fg="white", font=("Arial", 12, "bold"))
        self.deposit_button.pack(pady=5)

        self.withdraw_button = tk.Button(root, text="Withdraw", command=self.withdraw, bg="#FF5733", fg="white", font=("Arial", 12, "bold"))
        self.withdraw_button.pack(pady=5)

        self.log_button = tk.Button(root, text="View Log", command=self.view_log, bg="#555", fg="white", font=("Arial", 12, "bold"))
        self.log_button.pack(pady=5)

    def update_balance_display(self):
        self.balance_label.config(text=f"Balance: {self.account.balance}")

    def deposit(self):
        amount = self.get_amount()
        customer_name = self.get_customer_name()
        if amount and customer_name:
            threading.Thread(target=self.process_transaction, args=(self.account.deposit, amount, customer_name), daemon=True).start()

    def withdraw(self):
        amount = self.get_amount()
        customer_name = self.get_customer_name()
        if amount and customer_name:
            threading.Thread(target=self.process_transaction, args=(self.account.withdraw, amount, customer_name), daemon=True).start()

    def process_transaction(self, transaction_func, amount, customer_name):
        def run_transaction():
            result = transaction_func(amount, customer_name)

            # Debugging print statement (Check terminal output)
            print("Transaction Result:", result) 

            # Ensure UI updates happen in the main thread
            self.root.after(0, self.update_balance_display)

            # Show message box in the main thread
            self.root.after(0, lambda: messagebox.showinfo("Transaction", result))

        # Run transaction in a separate thread to avoid UI freezing
        threading.Thread(target=run_transaction, daemon=True).start()

    def view_log(self):
        try:
            with open("bank_transactions.log", "r") as f:
                logs = f.readlines()
            log_window = tk.Toplevel(self.root)
            log_window.title("Transaction Log")
            log_window.geometry("500x400")
            text_widget = tk.Text(log_window, wrap="word", font=("Arial", 10))
            text_widget.insert(tk.END, "".join(logs))
            text_widget.pack(expand=True, fill="both")
        except FileNotFoundError:
            messagebox.showerror("Error", "Log file not found!")

    def get_amount(self):
        try:
            amount = int(self.amount_entry.get())
            if amount <= 0:
                raise ValueError
            return amount
        except ValueError:
            messagebox.showerror("Invalid Input", "Please enter a valid amount.")
            return None

    def get_customer_name(self):
        customer_name = self.customer_entry.get().strip()
        if not customer_name:
            messagebox.showerror("Invalid Input", "Please enter a customer name.")
            return None
        return customer_name

# Run the Tkinter GUI
if __name__ == "__main__":
    account = BankAccount(balance=1000)  # Shared account
    root = tk.Tk()
    app = BankApp(root, account)
    root.mainloop()