import gradio as gr
from accounts import Account, get_share_price

# Initialize a single user account
account = None

def create_account(user_id, initial_deposit):
    global account
    try:
        account = Account(user_id, float(initial_deposit))
        return f"Account created for {user_id} with initial deposit ${initial_deposit}"
    except Exception as e:
        return f"Error: {str(e)}"

def deposit_funds(amount):
    global account
    if account is None:
        return "Error: No account created yet"
    try:
        account.deposit(float(amount))
        return f"Deposited ${amount}. New balance: ${account.cash_balance:.2f}"
    except Exception as e:
        return f"Error: {str(e)}"

def withdraw_funds(amount):
    global account
    if account is None:
        return "Error: No account created yet"
    try:
        account.withdraw(float(amount))
        return f"Withdrew ${amount}. New balance: ${account.cash_balance:.2f}"
    except Exception as e:
        return f"Error: {str(e)}"

def buy_shares(symbol, quantity):
    global account
    if account is None:
        return "Error: No account created yet"
    try:
        account.buy_shares(symbol.upper(), int(quantity))
        return f"Bought {quantity} shares of {symbol.upper()}. Cash balance: ${account.cash_balance:.2f}"
    except Exception as e:
        return f"Error: {str(e)}"

def sell_shares(symbol, quantity):
    global account
    if account is None:
        return "Error: No account created yet"
    try:
        account.sell_shares(symbol.upper(), int(quantity))
        return f"Sold {quantity} shares of {symbol.upper()}. Cash balance: ${account.cash_balance:.2f}"
    except Exception as e:
        return f"Error: {str(e)}"

def show_portfolio():
    global account
    if account is None:
        return "Error: No account created yet"
    
    portfolio_value = account.calculate_portfolio_value()
    profit_loss = account.calculate_profit_loss()
    holdings = account.get_holdings()
    
    result = f"Cash Balance: ${account.cash_balance:.2f}\n"
    result += f"Total Portfolio Value: ${portfolio_value:.2f}\n"
    result += f"Profit/Loss: ${profit_loss:.2f}\n\n"
    result += "Holdings:\n"
    
    if holdings:
        for symbol, qty in holdings.items():
            price = get_share_price(symbol)
            value = price * qty
            result += f"  {symbol}: {qty} shares @ ${price:.2f} = ${value:.2f}\n"
    else:
        result += "  No shares held\n"
    
    return result

def show_transactions():
    global account
    if account is None:
        return "Error: No account created yet"
    
    transactions = account.get_transaction_history()
    
    if not transactions:
        return "No transactions yet"
    
    result = "Transaction History:\n\n"
    for txn in transactions:
        result += f"{txn['timestamp']}\n"
        result += f"  Type: {txn['type']}\n"
        if txn['symbol']:
            result += f"  Symbol: {txn['symbol']}\n"
        if txn['quantity']:
            result += f"  Quantity: {txn['quantity']}\n"
        if txn['price']:
            result += f"  Price: ${txn['price']:.2f}\n"
        if txn['amount']:
            result += f"  Amount: ${txn['amount']:.2f}\n"
        result += "\n"
    
    return result

def show_stock_prices():
    return "Available Stocks:\nAAPL: $150.00\nTSLA: $600.00\nGOOGL: $2800.00"

# Create Gradio interface
with gr.Blocks(title="Trading Account Manager") as demo:
    gr.Markdown("# Trading Account Manager Demo")
    gr.Markdown("A simple prototype for managing a trading account with one user")
    
    with gr.Tab("Create Account"):
        with gr.Row():
            user_id_input = gr.Textbox(label="User ID", value="user123")
            initial_deposit_input = gr.Number(label="Initial Deposit ($)", value=10000)
        create_btn = gr.Button("Create Account")
        create_output = gr.Textbox(label="Result")
        create_btn.click(create_account, inputs=[user_id_input, initial_deposit_input], outputs=create_output)
    
    with gr.Tab("Deposit/Withdraw"):
        with gr.Row():
            with gr.Column():
                deposit_amount = gr.Number(label="Deposit Amount ($)", value=1000)
                deposit_btn = gr.Button("Deposit")
                deposit_output = gr.Textbox(label="Result")
                deposit_btn.click(deposit_funds, inputs=deposit_amount, outputs=deposit_output)
            
            with gr.Column():
                withdraw_amount = gr.Number(label="Withdraw Amount ($)", value=500)
                withdraw_btn = gr.Button("Withdraw")
                withdraw_output = gr.Textbox(label="Result")
                withdraw_btn.click(withdraw_funds, inputs=withdraw_amount, outputs=withdraw_output)
    
    with gr.Tab("Trade Shares"):
        gr.Markdown(show_stock_prices())
        
        with gr.Row():
            with gr.Column():
                buy_symbol = gr.Textbox(label="Stock Symbol", value="AAPL")
                buy_quantity = gr.Number(label="Quantity", value=10)
                buy_btn = gr.Button("Buy Shares")
                buy_output = gr.Textbox(label="Result")
                buy_btn.click(buy_shares, inputs=[buy_symbol, buy_quantity], outputs=buy_output)
            
            with gr.Column():
                sell_symbol = gr.Textbox(label="Stock Symbol", value="AAPL")
                sell_quantity = gr.Number(label="Quantity", value=5)
                sell_btn = gr.Button("Sell Shares")
                sell_output = gr.Textbox(label="Result")
                sell_btn.click(sell_shares, inputs=[sell_symbol, sell_quantity], outputs=sell_output)
    
    with gr.Tab("Portfolio"):
        portfolio_btn = gr.Button("Refresh Portfolio")
        portfolio_output = gr.Textbox(label="Portfolio Status", lines=10)
        portfolio_btn.click(show_portfolio, outputs=portfolio_output)
    
    with gr.Tab("Transaction History"):
        history_btn = gr.Button("Refresh History")
        history_output = gr.Textbox(label="Transactions", lines=15)
        history_btn.click(show_transactions, outputs=history_output)

if __name__ == "__main__":
    demo.launch()