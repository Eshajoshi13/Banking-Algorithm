from flask import Flask, render_template, request, redirect, url_for, flash

app = Flask(__name__)
app.secret_key = 'your_secret_key'

balance = 0.0
log = []


@app.route('/', methods=['GET', 'POST'])
def index():
    global balance
    if request.method == 'POST':
        name = request.form.get('customer_name')
        try:
            amount = float(request.form.get('amount'))
        except ValueError:
            flash("Invalid amount.", "error")
            return redirect(url_for('index'))

        action = request.form.get('action')
        if action == 'Deposit':
            balance += amount
            log.append(f"{name} deposited ${amount:.2f}")
            flash(f"Deposited ${amount:.2f} successfully.", "success")
        elif action == 'Withdraw':
            if amount > balance:
                flash("Insufficient funds.", "error")
            else:
                balance -= amount
                log.append(f"{name} withdrew ${amount:.2f}")
                flash(f"Withdrew ${amount:.2f} successfully.", "success")
        return redirect(url_for('index'))

    return render_template('index.html', balance=f"${balance:.2f}")

@app.route('/logs', methods=['GET'])  # GET is default, but include it explicitly
def get_log():
    # Return log page
    return render_template('log.html',logs=log)

if __name__ == '__main__':
    app.run(debug=True)
