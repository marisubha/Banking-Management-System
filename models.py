import sqlite3
from datetime import datetime

class Database:
    def __init__(self, db_name='bank_accounts.db'):
        self.conn = sqlite3.connect(db_name, check_same_thread=False)
        self.create_tables()
    
    def create_tables(self):
        cursor = self.conn.cursor()
        
        # Accounts table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS accounts (
                acc_number TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                balance REAL DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Transactions table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS transactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                acc_number TEXT NOT NULL,
                type TEXT NOT NULL,
                amount REAL NOT NULL,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (acc_number) REFERENCES accounts (acc_number)
            )
        ''')
        
        self.conn.commit()
    
    def create_account(self, name, acc_number, initial_deposit=0):
        cursor = self.conn.cursor()
        try:
            cursor.execute(
                "INSERT INTO accounts (name, acc_number, balance) VALUES (?, ?, ?)",
                (name, acc_number, initial_deposit)
            )
            
            if initial_deposit > 0:
                cursor.execute(
                    "INSERT INTO transactions (acc_number, type, amount) VALUES (?, ?, ?)",
                    (acc_number, 'deposit', initial_deposit)
                )
            
            self.conn.commit()
            return True
        except sqlite3.IntegrityError:
            return False
    
    def get_account(self, acc_number):
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM accounts WHERE acc_number = ?", (acc_number,))
        account = cursor.fetchone()
        
        if account:
            return {
                'name': account[1],
                'acc_number': account[0],
                'balance': account[2],
                'created_at': account[3]
            }
        return None
    
    def deposit(self, acc_number, amount):
        cursor = self.conn.cursor()
        
        # Check if account exists
        cursor.execute("SELECT balance FROM accounts WHERE acc_number = ?", (acc_number,))
        account = cursor.fetchone()
        
        if not account:
            return False
        
        # Update balance
        new_balance = account[0] + amount
        cursor.execute(
            "UPDATE accounts SET balance = ? WHERE acc_number = ?",
            (new_balance, acc_number)
        )
        
        # Record transaction
        cursor.execute(
            "INSERT INTO transactions (acc_number, type, amount) VALUES (?, ?, ?)",
            (acc_number, 'deposit', amount)
        )
        
        self.conn.commit()
        return True
    
    def withdraw(self, acc_number, amount):
        cursor = self.conn.cursor()
        
        # Check if account exists and has sufficient balance
        cursor.execute("SELECT balance FROM accounts WHERE acc_number = ?", (acc_number,))
        account = cursor.fetchone()
        
        if not account or account[0] < amount:
            return False
        
        # Update balance
        new_balance = account[0] - amount
        cursor.execute(
            "UPDATE accounts SET balance = ? WHERE acc_number = ?",
            (new_balance, acc_number)
        )
        
        # Record transaction
        cursor.execute(
            "INSERT INTO transactions (acc_number, type, amount) VALUES (?, ?, ?)",
            (acc_number, 'withdraw', amount)
        )
        
        self.conn.commit()
        return True
    
    def get_transactions(self, acc_number, limit=50):
        cursor = self.conn.cursor()
        cursor.execute('''
            SELECT type, amount, timestamp 
            FROM transactions 
            WHERE acc_number = ? 
            ORDER BY timestamp DESC 
            LIMIT ?
        ''', (acc_number, limit))
        
        transactions = []
        for row in cursor.fetchall():
            transaction_type = "Deposited" if row[0] == 'deposit' else "Withdrawn"
            transactions.append({
                'type': row[0],
                'amount': row[1],
                'timestamp': row[2],
                'description': f"{transaction_type}: ₹{row[1]}"
            })
        
        return transactions
    
    def get_balance(self, acc_number):
        cursor = self.conn.cursor()
        cursor.execute("SELECT balance FROM accounts WHERE acc_number = ?", (acc_number,))
        result = cursor.fetchone()
        return result[0] if result else None

    def get_all_accounts(self):
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM accounts")
        accounts = []
        for row in cursor.fetchall():
            accounts.append({
                'acc_number': row[0],
                'name': row[1],
                'balance': row[2],
                'created_at': row[3]
            })
        return accounts

    def close(self):
        self.conn.close()