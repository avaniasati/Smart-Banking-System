from flask import Flask, jsonify, request
from flask_cors import CORS
from datetime import datetime
import sqlite3 #Python, give me tools to work with databases.

app = Flask(__name__) #creates a flask application
CORS(app) #allows frontend and backend to communicate

def saveTransaction(message):

    cursor.execute(

        """
        INSERT INTO Transactions(details)
        VALUES(?)
        """,

        (message,)
    )

    connection.commit()

connection = sqlite3.connect(   #Open bank.db
    "bank.db",
    check_same_thread=False
)

cursor = connection.cursor()   #Database Controller

try:
    cursor.execute(
        """
        ALTER TABLE Accounts
        ADD COLUMN createdAt TEXT
        """
    )

    connection.commit()

except:
    pass

cursor.execute(
    """
    CREATE TABLE IF NOT EXISTS Accounts(

        accountNumber INTEGER PRIMARY KEY,

        name TEXT,

        balance INTEGER,

        createdAt TEXT

    )
    """
)


connection.commit()

cursor.execute(
    """
    CREATE TABLE IF NOT EXISTS Transactions(

        id INTEGER PRIMARY KEY AUTOINCREMENT,

        details TEXT

    )
    """
)

connection.commit()

cursor.execute(
    "SELECT MAX(accountNumber) FROM Accounts"
)

result = cursor.fetchone()

if result[0] is None:
    nextAccountNumber = 1001
else:
    nextAccountNumber = result[0] + 1

@app.route("/account/<int:accountNumber>")
def getAccountByNumber(accountNumber):
    
    cursor.execute(

        """
        SELECT * FROM Accounts
        WHERE accountNumber = ?
        """,

        (accountNumber,)
    )

    data = cursor.fetchone()

    if data is None:

        return jsonify({

            "message": "Account Not Found"

        })

    return jsonify({

        "accountNumber": data[0],
        "name": data[1],
        "balance": data[2],
        "createdAt": data[3]

    })

@app.route("/dbaccounts")
def dbAccounts():

    cursor.execute(
        "SELECT * FROM Accounts"
    )

    data = cursor.fetchall()

    result = []

    for row in data:

        result.append({

            "accountNumber": row[0],
            "name": row[1],
            "balance": row[2]

        })

    return jsonify(result)

@app.route("/account")
def accountDetails():

    cursor.execute(
        "SELECT * FROM Accounts LIMIT 1"
    )

    data = cursor.fetchone()

    if data is None:

        return jsonify({

            "message": "No Accounts Found"

        })

    account = {

        "accountNumber": data[0],
        "name": data[1],
        "balance": data[2],
        "createdAt": data[3]

    }

    return jsonify(account)

@app.route("/") #this is known as route=urlpath
def home(): #defines a function
    return "Welcome to Smart Banking System"


@app.route("/transfer/<int:sender>/<int:receiver>/<int:amount>")
def transfer(sender, receiver, amount):

    if amount <= 0:

        return jsonify({

            "message": "Invalid Amount"

        })
    
    if sender == receiver:

        return jsonify({

            "message": "Cannot Transfer To Same Account"

        })
    
    cursor.execute(

        """
        SELECT balance
        FROM Accounts
        WHERE accountNumber = ?
        """,

        (sender,)

    )

    senderData = cursor.fetchone()

    if senderData is None:

        return jsonify({

            "message": "Sender Account Not Found"

        })

    if amount > senderData[0]:

        return jsonify({

            "message": "Insufficient Balance"

        })

    cursor.execute(

        """
        SELECT *
        FROM Accounts
        WHERE accountNumber = ?
        """,

        (receiver,)

    )

    receiverData = cursor.fetchone()

    if receiverData is None:

        return jsonify({

            "message": "Receiver Account Not Found"

        })

    cursor.execute(

        """
        UPDATE Accounts
        SET balance = balance - ?
        WHERE accountNumber = ?
        """,

        (amount, sender)

    )

    cursor.execute(

        """
        UPDATE Accounts
        SET balance = balance + ?
        WHERE accountNumber = ?
        """,

        (amount, receiver)

    )

    connection.commit()

    saveTransaction(
        f"{datetime.now()} - Transfer Rs.{amount} from A/C {sender} to A/C {receiver}"
    )

    return jsonify({

        "message": "Transfer Successful"

    })

@app.route("/searchByName/<string:name>")
def searchByName(name):

    cursor.execute(

        """
        SELECT *
        FROM Accounts
        WHERE name LIKE ?
        """,

        (f"%{name}%",)

    )

    data = cursor.fetchall()

    result = []

    for row in data:

        result.append({

            "accountNumber": row[0],
            "name": row[1],
            "balance": row[2],
            "createdAt": row[3]

        })

    return jsonify(result)

@app.route("/deleteAccount/<int:accountNumber>")
def deleteAccount(accountNumber):

    cursor.execute(

        """
        SELECT *
        FROM Accounts
        WHERE accountNumber = ?
        """,

        (accountNumber,)
    )

    data = cursor.fetchone()

    if data is None:

        return jsonify({

            "message": "Account Not Found"

        })

    cursor.execute(

        """
        DELETE FROM Accounts
        WHERE accountNumber = ?
        """,

        (accountNumber,)

    )

    connection.commit()
    
    saveTransaction(
        f"{datetime.now()} - Deleted Account {accountNumber}"
    )

    return jsonify({

        "message": "Account Deleted Successfully"

    })
@app.route("/deposit/<int:accountNumber>/<int:amount>")
def deposit(accountNumber, amount):

    cursor.execute(

        """
        SELECT *
        FROM Accounts
        WHERE accountNumber = ?
        """,

        (accountNumber,)
    )

    if amount <= 0:

        return jsonify({

            "message": "Invalid Amount"

        })
    
    data = cursor.fetchone()

    if data is None:

        return jsonify({

            "message": "Account Not Found"

        })

    cursor.execute(

        """
        UPDATE Accounts
        SET balance = balance + ?
        WHERE accountNumber = ?
        """,

        (amount, accountNumber)

    )

    connection.commit()

    saveTransaction(
        f"{datetime.now()} - Deposited Rs.{amount} into A/C {accountNumber}"
    )

    return jsonify({

        "message": "Deposit Successful"

    })

@app.route("/withdraw/<int:accountNumber>/<int:amount>")
def withdraw(accountNumber, amount):

    cursor.execute(

        """
        SELECT balance
        FROM Accounts
        WHERE accountNumber = ?
        """,

        (accountNumber,)
    )

    if amount <= 0:

        return jsonify({

            "message": "Invalid Amount"

        })

    data = cursor.fetchone()

    if data is None:

        return jsonify({

            "message": "Account Not Found"

        })

    if amount > data[0]:

        return jsonify({

            "message": "Insufficient Balance"

        })

    cursor.execute(

        """
        UPDATE Accounts
        SET balance = balance - ?
        WHERE accountNumber = ?
        """,

        (amount, accountNumber)

    )

    connection.commit()

    saveTransaction(
        f"{datetime.now()} - Withdraw Rs.{amount} from A/C {accountNumber}"
    )

    return jsonify({

        "message": "Withdrawal Successful"

    })

@app.route("/transactions")
def getTransactions():

    cursor.execute(
        """
        SELECT details
        FROM Transactions
        ORDER BY id DESC
        """
    )

    data = cursor.fetchall()

    result = []

    for row in data:

        result.append(row[0])

    return jsonify({

        "transactions": result

    })

@app.route("/createAccount", methods=["POST"])
def createAccount():

    global nextAccountNumber

    data = request.get_json()
    if not data or "name" not in data or data["name"].strip() == "":

        return jsonify({

            "message": "Name is required"

        })
    newAccount = {

        "accountNumber": nextAccountNumber,
        "name": data["name"],
        "balance": 0,
        "createdAt": str(datetime.now())

    }

    cursor.execute(

        """
        INSERT INTO Accounts(
            accountNumber,
            name,
            balance,
            createdAt
        )
        VALUES (?, ?, ?, ?)
        """,

        (
            newAccount["accountNumber"],
            newAccount["name"],
            newAccount["balance"],
            newAccount["createdAt"]
        )

    )

    connection.commit()
    

    saveTransaction(
        f"{datetime.now()} - Created Account {newAccount['accountNumber']}"
    )
    nextAccountNumber += 1

    return jsonify({

        "message": "Account Created Successfully",
        "account": newAccount

    })

@app.route("/updateName/<int:accountNumber>", methods=["POST"])
def updateName(accountNumber):

    data = request.get_json()

    if not data or "name" not in data:
        return jsonify({
            "message": "Name is required"
        })

    cursor.execute(

        """
        SELECT *
        FROM Accounts
        WHERE accountNumber = ?
        """,

        (accountNumber,)
    )

    account = cursor.fetchone()

    if account is None:

        return jsonify({

            "message": "Account Not Found"

        })

    cursor.execute(

        """
        UPDATE Accounts
        SET name = ?
        WHERE accountNumber = ?
        """,

        (data["name"], accountNumber)

    )

    connection.commit()

    saveTransaction(
        f"{datetime.now()} - Updated Name of Account {accountNumber}"
    )

    return jsonify({

        "message": "Name Updated Successfully"

    })

@app.route("/dashboard")
def dashboard():

    cursor.execute(
        "SELECT MAX(balance) FROM Accounts"
    )

    highestBalance = cursor.fetchone()[0]

    cursor.execute(
        "SELECT MIN(balance) FROM Accounts"
    )

    lowestBalance = cursor.fetchone()[0]

    cursor.execute(
        "SELECT COUNT(*) FROM Accounts"
    )

    totalAccounts = cursor.fetchone()[0]

    cursor.execute(
        "SELECT SUM(balance) FROM Accounts"
    )

    totalBalance = cursor.fetchone()[0]

    if totalBalance is None:
        totalBalance = 0

    return jsonify({

        "totalAccounts": totalAccounts,
        "totalBalance": totalBalance,
        "highestBalance": highestBalance,
        "lowestBalance": lowestBalance

    })

@app.route("/statement/<int:accountNumber>")
def statement(accountNumber):

    cursor.execute(

        """
        SELECT details
        FROM Transactions
        WHERE details LIKE ?
        ORDER BY id DESC
        """,

        (f"%{accountNumber}%",)

    )

    data = cursor.fetchall()

    result = []

    for row in data:
        result.append(row[0])

    return jsonify({

        "statement": result

    })

if __name__ == "__main__":
    app.run(debug=True) #starts the server