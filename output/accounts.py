# accounts.py
from datetime import datetime
from typing import Dict, List, Tuple

class Account:
    """
    A class to manage a user's account in a trading simulation platform.
    """

    def __init__(self, user_id: str, initial_deposit: float) -> None:
        """
        Initialize a new account with a user ID and an initial deposit.
        
        Parameters:
        - user_id: A unique identifier for the user.
        - initial_deposit: The initial amount of funds deposited in the account.
        """
        self.user_id = user_id
        self.initial_deposit = initial_deposit
        self.cash_balance = initial_deposit
        self.holdings: Dict[str, int] = {}  # symbol -> quantity
        self.transaction_history: List[Dict] = []
        
        # Record initial deposit transaction
        self._record_transaction('DEPOSIT', None, None, initial_deposit, None)

    def deposit(self, amount: float) -> None:
        """
        Deposit funds into the account.
        
        Parameters:
        - amount: The amount to be deposited.
        """
        if amount <= 0:
            raise ValueError("Deposit amount must be positive")
        
        self.cash_balance += amount
        self._record_transaction('DEPOSIT', None, None, amount, None)

    def withdraw(self, amount: float) -> None:
        """
        Withdraw funds from the account, ensuring the balance does not go negative.
        
        Parameters:
        - amount: The amount to withdraw from the account.
        
        Raises:
        - ValueError: If the withdrawal amount exceeds the available balance.
        """
        if amount <= 0:
            raise ValueError("Withdrawal amount must be positive")
        
        if amount > self.cash_balance:
            raise ValueError(f"Insufficient funds. Available balance: {self.cash_balance}")
        
        self.cash_balance -= amount
        self._record_transaction('WITHDRAW', None, None, amount, None)

    def buy_shares(self, symbol: str, quantity: int) -> None:
        """
        Buy shares of a specified stock.
        
        Parameters:
        - symbol: The stock symbol to purchase.
        - quantity: The number of shares to purchase.
        
        Raises:
        - ValueError: If the purchase exceeds the available funds.
        """
        if quantity <= 0:
            raise ValueError("Quantity must be positive")
        
        price = get_share_price(symbol)
        if price == 0.0:
            raise ValueError(f"Unknown stock symbol: {symbol}")
        
        total_cost = price * quantity
        
        if total_cost > self.cash_balance:
            raise ValueError(f"Insufficient funds. Cost: {total_cost}, Available: {self.cash_balance}")
        
        self.cash_balance -= total_cost
        
        if symbol in self.holdings:
            self.holdings[symbol] += quantity
        else:
            self.holdings[symbol] = quantity
        
        self._record_transaction('BUY', symbol, quantity, total_cost, price)

    def sell_shares(self, symbol: str, quantity: int) -> None:
        """
        Sell shares of a specified stock.
        
        Parameters:
        - symbol: The stock symbol to sell.
        - quantity: The number of shares to sell.
        
        Raises:
        - ValueError: If the user tries to sell more shares than they own.
        """
        if quantity <= 0:
            raise ValueError("Quantity must be positive")
        
        if symbol not in self.holdings or self.holdings[symbol] < quantity:
            owned = self.holdings.get(symbol, 0)
            raise ValueError(f"Insufficient shares. Trying to sell {quantity}, but only own {owned}")
        
        price = get_share_price(symbol)
        total_value = price * quantity
        
        self.cash_balance += total_value
        self.holdings[symbol] -= quantity
        
        # Remove symbol from holdings if quantity reaches 0
        if self.holdings[symbol] == 0:
            del self.holdings[symbol]
        
        self._record_transaction('SELL', symbol, quantity, total_value, price)

    def calculate_portfolio_value(self) -> float:
        """
        Calculate the total value of the user's current portfolio.
        
        Returns:
        - The total portfolio value.
        """
        total_shares_value = 0.0
        
        for symbol, quantity in self.holdings.items():
            price = get_share_price(symbol)
            total_shares_value += price * quantity
        
        return self.cash_balance + total_shares_value

    def calculate_profit_loss(self) -> float:
        """
        Calculate the profit or loss of the user's portfolio from the initial deposit.
        
        Returns:
        - The net profit or loss.
        """
        current_value = self.calculate_portfolio_value()
        return current_value - self.initial_deposit

    def get_holdings(self) -> dict:
        """
        Report the current holdings of the user in terms of shares owned.
        
        Returns:
        - A dictionary with stock symbols as keys and share quantities as values.
        """
        return self.holdings.copy()

    def get_transaction_history(self) -> list:
        """
        List all transactions made by the user.
        
        Returns:
        - A list of transaction records, each containing details such as type, symbol, quantity, 
          price, and timestamp.
        """
        return self.transaction_history.copy()
    
    def _record_transaction(self, transaction_type: str, symbol: str = None, 
                          quantity: int = None, amount: float = None, 
                          price: float = None) -> None:
        """
        Internal method to record a transaction.
        
        Parameters:
        - transaction_type: Type of transaction (DEPOSIT, WITHDRAW, BUY, SELL)
        - symbol: Stock symbol (for buy/sell transactions)
        - quantity: Number of shares (for buy/sell transactions)
        - amount: Amount of money involved
        - price: Price per share (for buy/sell transactions)
        """
        transaction = {
            'type': transaction_type,
            'timestamp': datetime.now().isoformat(),
            'symbol': symbol,
            'quantity': quantity,
            'amount': amount,
            'price': price
        }
        self.transaction_history.append(transaction)

# Test function implementation
def get_share_price(symbol: str) -> float:
    """
    Get the current price of a share. 
    This is a test implementation that returns fixed prices for known stock symbols.
    
    Parameters:
    - symbol: The stock symbol to get the price for.
    
    Returns:
    - The current price of the stock.
    
    Note: This function can be replaced by a real API call in production.
    """
    prices = {
        'AAPL': 150.0,
        'TSLA': 600.0,
        'GOOGL': 2800.0
    }
    return prices.get(symbol, 0.0)