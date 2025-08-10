from flask import Flask, request, jsonify, render_template
import threading
import time
import random
import logging

app = Flask(__name__)

# Configure Logging
logging.basicConfig(
    filename="bank_transactions.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

class BankAccount:
    def __init__(self, balance=1000):
        self.balance = balance
        self.lock = threading.Lock()

    def deposit(self, amount, customer_name):
        with self.lock:
            logging.info(f"{customer_name} is depositing {amount}")
            time.sleep(random.uniform(0.1, 0.5))
            self.balance += amount
            logging.info(f"Deposit successful. New balance: {self.balance}")
            return f"{customer_name} deposited {amount}. New Balance: {self.balance}"

    def withdraw(self, amount, customer_name):
        with self.lock:
            if self.balance >= amount:
                logging.info(f"{customer_name} is withdrawing {amount}")
                time.sleep(random.uniform(0.1, 0.5))
                self.balance -= amount
                logging.info(f"Withdrawal successful. New balance: {self.balance}")
                return f"{customer_name} withdrew {amount}. New Balance: {self.balance}"
            else:
                logging.warning(f"{customer_name} tried to withdraw {amount} but insufficient funds.")
                return f"{customer_name} attempted to withdraw {amount}, but insufficient balance!"

# Shared bank account instance
account = BankAccount()

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/balance")
def get_balance():
    return jsonify({"balance": account.balance})

@app.route("/deposit", methods=["POST"])
def deposit():
    data = request.json
    amount = int(data.get("amount", 0))
    customer = data.get("customer", "").strip()
    if amount <= 0 or not customer:
        return jsonify({"error": "Invalid input"}), 400
    result = account.deposit(amount, customer)
    return jsonify({"message": result, "balance": account.balance})

@app.route("/withdraw", methods=["POST"])
def withdraw():
    data = request.json
    amount = int(data.get("amount", 0))
    customer = data.get("customer", "").strip()
    if amount <= 0 or not customer:
        return jsonify({"error": "Invalid input"}), 400
    result = account.withdraw(amount, customer)
    return jsonify({"message": result, "balance": account.balance})

@app.route("/log")
def get_log():
    try:
        with open("bank_transactions.log", "r") as f:
            logs = f.readlines()
        return "<br>".join(logs[-100:])
    except FileNotFoundError:
        return "Log file not found."

if __name__ == "__main__":
    app.run(debug=True)
