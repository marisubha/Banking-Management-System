from flask import Flask, request, jsonify
from flask_cors import CORS
from models import Database
import json

app = Flask(__name__)
CORS(app)  # Enable CORS for all routes
db = Database()

# Initialize with sample accounts
def initialize_sample_data():
    # Check if sample accounts already exist
    accounts = db.get_all_accounts()
    if len(accounts) == 0:
        db.create_account("John Doe", "123456", 5000)
        db.create_account("Jane Smith", "789012", 12000)
        print("Sample accounts created!")

# Initialize sample data
initialize_sample_data()

@app.route('/')
def home():
    return jsonify({
        "message": "Banking System API",
        "endpoints": {
            "create_account": "POST /api/create_account",
            "login": "POST /api/login",
            "deposit": "POST /api/deposit",
            "withdraw": "POST /api/withdraw",
            "balance": "GET /api/balance/<acc_number>",
            "transactions": "GET /api/transactions/<acc_number>"
        }
    })

@app.route('/api/create_account', methods=['POST'])
def create_account():
    try:
        data = request.get_json()
        name = data.get('name')
        acc_number = data.get('acc_number')
        initial_deposit = float(data.get('initial_deposit', 0))
        
        if not name or not acc_number:
            return jsonify({"success": False, "message": "Name and account number are required"}), 400
        
        if initial_deposit < 0:
            return jsonify({"success": False, "message": "Initial deposit cannot be negative"}), 400
        
        success = db.create_account(name, acc_number, initial_deposit)
        
        if success:
            return jsonify({
                "success": True,
                "message": "Account created successfully",
                "account": {
                    "name": name,
                    "acc_number": acc_number,
                    "balance": initial_deposit
                }
            })
        else:
            return jsonify({"success": False, "message": "Account number already exists"}), 400
    
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500

@app.route('/api/login', methods=['POST'])
def login():
    try:
        data = request.get_json()
        acc_number = data.get('acc_number')
        
        if not acc_number:
            return jsonify({"success": False, "message": "Account number is required"}), 400
        
        account = db.get_account(acc_number)
        
        if account:
            return jsonify({
                "success": True,
                "message": "Login successful",
                "account": account
            })
        else:
            return jsonify({"success": False, "message": "Account not found"}), 404
    
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500

@app.route('/api/deposit', methods=['POST'])
def deposit():
    try:
        data = request.get_json()
        acc_number = data.get('acc_number')
        amount = float(data.get('amount', 0))
        
        if not acc_number:
            return jsonify({"success": False, "message": "Account number is required"}), 400
        
        if amount <= 0:
            return jsonify({"success": False, "message": "Amount must be greater than 0"}), 400
        
        success = db.deposit(acc_number, amount)
        
        if success:
            new_balance = db.get_balance(acc_number)
            return jsonify({
                "success": True,
                "message": "Deposit successful",
                "new_balance": new_balance
            })
        else:
            return jsonify({"success": False, "message": "Account not found"}), 404
    
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500

@app.route('/api/withdraw', methods=['POST'])
def withdraw():
    try:
        data = request.get_json()
        acc_number = data.get('acc_number')
        amount = float(data.get('amount', 0))
        
        if not acc_number:
            return jsonify({"success": False, "message": "Account number is required"}), 400
        
        if amount <= 0:
            return jsonify({"success": False, "message": "Amount must be greater than 0"}), 400
        
        success = db.withdraw(acc_number, amount)
        
        if success:
            new_balance = db.get_balance(acc_number)
            return jsonify({
                "success": True,
                "message": "Withdrawal successful",
                "new_balance": new_balance
            })
        else:
            return jsonify({"success": False, "message": "Insufficient balance or account not found"}), 400
    
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500

@app.route('/api/balance/<acc_number>', methods=['GET'])
def get_balance(acc_number):
    try:
        balance = db.get_balance(acc_number)
        
        if balance is not None:
            return jsonify({
                "success": True,
                "balance": balance
            })
        else:
            return jsonify({"success": False, "message": "Account not found"}), 404
    
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500

@app.route('/api/transactions/<acc_number>', methods=['GET'])
def get_transactions(acc_number):
    try:
        limit = request.args.get('limit', 50, type=int)
        transactions = db.get_transactions(acc_number, limit)
        
        if transactions is not None:
            return jsonify({
                "success": True,
                "transactions": transactions
            })
        else:
            return jsonify({"success": False, "message": "Account not found"}), 404
    
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500

@app.route('/api/accounts', methods=['GET'])
def get_all_accounts():
    try:
        accounts = db.get_all_accounts()
        return jsonify({
            "success": True,
            "accounts": accounts,
            "count": len(accounts)
        })
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500

if __name__ == '__main__':
    print("Starting Banking System API...")
    print("Sample accounts available:")
    print("  Account 123456 (John Doe) - Balance: ₹5000")
    print("  Account 789012 (Jane Smith) - Balance: ₹12000")
    print("\nAPI running at: http://localhost:5000")
    app.run(debug=True, port=5000)