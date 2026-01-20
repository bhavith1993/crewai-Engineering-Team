import unittest
from datetime import datetime
from accounts import Account, get_share_price


class TestGetSharePrice(unittest.TestCase):
    """Test cases for the get_share_price function."""
    
    def test_known_symbols(self):
        """Test that known stock symbols return correct prices."""
        self.assertEqual(get_share_price('AAPL'), 150.0)
        self.assertEqual(get_share_price('TSLA'), 600.0)
        self.assertEqual(get_share_price('GOOGL'), 2800.0)
    
    def test_unknown_symbol(self):
        """Test that unknown stock symbols return 0.0."""
        self.assertEqual(get_share_price('UNKNOWN'), 0.0)
        self.assertEqual(get_share_price('XYZ'), 0.0)


class TestAccountInitialization(unittest.TestCase):
    """Test cases for Account initialization."""
    
    def test_init_with_valid_values(self):
        """Test account initialization with valid values."""
        account = Account('user123', 10000.0)
        self.assertEqual(account.user_id, 'user123')
        self.assertEqual(account.initial_deposit, 10000.0)
        self.assertEqual(account.cash_balance, 10000.0)
        self.assertEqual(account.holdings, {})
        self.assertEqual(len(account.transaction_history), 1)
    
    def test_init_records_deposit_transaction(self):
        """Test that initialization records a deposit transaction."""
        account = Account('user123', 5000.0)
        self.assertEqual(len(account.transaction_history), 1)
        transaction = account.transaction_history[0]
        self.assertEqual(transaction['type'], 'DEPOSIT')
        self.assertEqual(transaction['amount'], 5000.0)
        self.assertIsNone(transaction['symbol'])
        self.assertIsNone(transaction['quantity'])


class TestDeposit(unittest.TestCase):
    """Test cases for deposit method."""
    
    def setUp(self):
        """Set up test account before each test."""
        self.account = Account('user123', 10000.0)
    
    def test_deposit_positive_amount(self):
        """Test depositing a positive amount."""
        initial_balance = self.account.cash_balance
        self.account.deposit(5000.0)
        self.assertEqual(self.account.cash_balance, initial_balance + 5000.0)
    
    def test_deposit_records_transaction(self):
        """Test that deposit records a transaction."""
        initial_count = len(self.account.transaction_history)
        self.account.deposit(3000.0)
        self.assertEqual(len(self.account.transaction_history), initial_count + 1)
        transaction = self.account.transaction_history[-1]
        self.assertEqual(transaction['type'], 'DEPOSIT')
        self.assertEqual(transaction['amount'], 3000.0)
    
    def test_deposit_zero_raises_error(self):
        """Test that depositing zero raises ValueError."""
        with self.assertRaises(ValueError) as context:
            self.account.deposit(0)
        self.assertIn('must be positive', str(context.exception))
    
    def test_deposit_negative_raises_error(self):
        """Test that depositing negative amount raises ValueError."""
        with self.assertRaises(ValueError) as context:
            self.account.deposit(-100.0)
        self.assertIn('must be positive', str(context.exception))


class TestWithdraw(unittest.TestCase):
    """Test cases for withdraw method."""
    
    def setUp(self):
        """Set up test account before each test."""
        self.account = Account('user123', 10000.0)
    
    def test_withdraw_valid_amount(self):
        """Test withdrawing a valid amount."""
        initial_balance = self.account.cash_balance
        self.account.withdraw(3000.0)
        self.assertEqual(self.account.cash_balance, initial_balance - 3000.0)
    
    def test_withdraw_records_transaction(self):
        """Test that withdrawal records a transaction."""
        initial_count = len(self.account.transaction_history)
        self.account.withdraw(2000.0)
        self.assertEqual(len(self.account.transaction_history), initial_count + 1)
        transaction = self.account.transaction_history[-1]
        self.assertEqual(transaction['type'], 'WITHDRAW')
        self.assertEqual(transaction['amount'], 2000.0)
    
    def test_withdraw_exceeds_balance(self):
        """Test that withdrawing more than balance raises ValueError."""
        with self.assertRaises(ValueError) as context:
            self.account.withdraw(15000.0)
        self.assertIn('Insufficient funds', str(context.exception))
    
    def test_withdraw_zero_raises_error(self):
        """Test that withdrawing zero raises ValueError."""
        with self.assertRaises(ValueError) as context:
            self.account.withdraw(0)
        self.assertIn('must be positive', str(context.exception))
    
    def test_withdraw_negative_raises_error(self):
        """Test that withdrawing negative amount raises ValueError."""
        with self.assertRaises(ValueError) as context:
            self.account.withdraw(-500.0)
        self.assertIn('must be positive', str(context.exception))


class TestBuyShares(unittest.TestCase):
    """Test cases for buy_shares method."""
    
    def setUp(self):
        """Set up test account before each test."""
        self.account = Account('user123', 10000.0)
    
    def test_buy_shares_valid(self):
        """Test buying shares with sufficient funds."""
        initial_balance = self.account.cash_balance
        self.account.buy_shares('AAPL', 10)
        expected_cost = 150.0 * 10
        self.assertEqual(self.account.cash_balance, initial_balance - expected_cost)
        self.assertEqual(self.account.holdings['AAPL'], 10)
    
    def test_buy_shares_multiple_times_same_symbol(self):
        """Test buying the same stock multiple times accumulates holdings."""
        self.account.buy_shares('AAPL', 5)
        self.account.buy_shares('AAPL', 3)
        self.assertEqual(self.account.holdings['AAPL'], 8)
    
    def test_buy_shares_different_symbols(self):
        """Test buying different stock symbols."""
        self.account.buy_shares('AAPL', 10)
        self.account.buy_shares('TSLA', 5)
        self.assertEqual(self.account.holdings['AAPL'], 10)
        self.assertEqual(self.account.holdings['TSLA'], 5)
    
    def test_buy_shares_records_transaction(self):
        """Test that buying shares records a transaction."""
        initial_count = len(self.account.transaction_history)
        self.account.buy_shares('AAPL', 10)
        self.assertEqual(len(self.account.transaction_history), initial_count + 1)
        transaction = self.account.transaction_history[-1]
        self.assertEqual(transaction['type'], 'BUY')
        self.assertEqual(transaction['symbol'], 'AAPL')
        self.assertEqual(transaction['quantity'], 10)
        self.assertEqual(transaction['price'], 150.0)
    
    def test_buy_shares_insufficient_funds(self):
        """Test that buying shares with insufficient funds raises ValueError."""
        with self.assertRaises(ValueError) as context:
            self.account.buy_shares('GOOGL', 10)
        self.assertIn('Insufficient funds', str(context.exception))
    
    def test_buy_shares_zero_quantity(self):
        """Test that buying zero shares raises ValueError."""
        with self.assertRaises(ValueError) as context:
            self.account.buy_shares('AAPL', 0)
        self.assertIn('must be positive', str(context.exception))
    
    def test_buy_shares_negative_quantity(self):
        """Test that buying negative shares raises ValueError."""
        with self.assertRaises(ValueError) as context:
            self.account.buy_shares('AAPL', -5)
        self.assertIn('must be positive', str(context.exception))
    
    def test_buy_shares_unknown_symbol(self):
        """Test that buying shares of unknown symbol raises ValueError."""
        with self.assertRaises(ValueError) as context:
            self.account.buy_shares('UNKNOWN', 10)
        self.assertIn('Unknown stock symbol', str(context.exception))


class TestSellShares(unittest.TestCase):
    """Test cases for sell_shares method."""
    
    def setUp(self):
        """Set up test account before each test."""
        self.account = Account('user123', 10000.0)
        self.account.buy_shares('AAPL', 20)
    
    def test_sell_shares_valid(self):
        """Test selling shares that are owned."""
        balance_before = self.account.cash_balance
        self.account.sell_shares('AAPL', 10)
        expected_value = 150.0 * 10
        self.assertEqual(self.account.cash_balance, balance_before + expected_value)
        self.assertEqual(self.account.holdings['AAPL'], 10)
    
    def test_sell_all_shares_removes_from_holdings(self):
        """Test that selling all shares removes the symbol from holdings."""
        self.account.sell_shares('AAPL', 20)
        self.assertNotIn('AAPL', self.account.holdings)
    
    def test_sell_shares_records_transaction(self):
        """Test that selling shares records a transaction."""
        initial_count = len(self.account.transaction_history)
        self.account.sell_shares('AAPL', 10)
        self.assertEqual(len(self.account.transaction_history), initial_count + 1)
        transaction = self.account.transaction_history[-1]
        self.assertEqual(transaction['type'], 'SELL')
        self.assertEqual(transaction['symbol'], 'AAPL')
        self.assertEqual(transaction['quantity'], 10)
        self.assertEqual(transaction['price'], 150.0)
    
    def test_sell_shares_not_owned(self):
        """Test that selling shares not owned raises ValueError."""
        with self.assertRaises(ValueError) as context:
            self.account.sell_shares('TSLA', 5)
        self.assertIn('Insufficient shares', str(context.exception))
    
    def test_sell_more_shares_than_owned(self):
        """Test that selling more shares than owned raises ValueError."""
        with self.assertRaises(ValueError) as context:
            self.account.sell_shares('AAPL', 30)
        self.assertIn('Insufficient shares', str(context.exception))
    
    def test_sell_shares_zero_quantity(self):
        """Test that selling zero shares raises ValueError."""
        with self.assertRaises(ValueError) as context:
            self.account.sell_shares('AAPL', 0)
        self.assertIn('must be positive', str(context.exception))
    
    def test_sell_shares_negative_quantity(self):
        """Test that selling negative shares raises ValueError."""
        with self.assertRaises(ValueError) as context:
            self.account.sell_shares('AAPL', -5)
        self.assertIn('must be positive', str(context.exception))


class TestCalculatePortfolioValue(unittest.TestCase):
    """Test cases for calculate_portfolio_value method."""
    
    def setUp(self):
        """Set up test account before each test."""
        self.account = Account('user123', 10000.0)
    
    def test_portfolio_value_cash_only(self):
        """Test portfolio value with only cash."""
        self.assertEqual(self.account.calculate_portfolio_value(), 10000.0)
    
    def test_portfolio_value_with_holdings(self):
        """Test portfolio value with cash and holdings."""
        self.account.buy_shares('AAPL', 10)
        expected_value = self.account.cash_balance + (10 * 150.0)
        self.assertEqual(self.account.calculate_portfolio_value(), expected_value)
    
    def test_portfolio_value_multiple_holdings(self):
        """Test portfolio value with multiple stock holdings."""
        self.account.buy_shares('AAPL', 10)
        self.account.buy_shares('TSLA', 5)
        cash = self.account.cash_balance
        holdings_value = (10 * 150.0) + (5 * 600.0)
        expected_value = cash + holdings_value
        self.assertEqual(self.account.calculate_portfolio_value(), expected_value)


class TestCalculateProfitLoss(unittest.TestCase):
    """Test cases for calculate_profit_loss method."""
    
    def setUp(self):
        """Set up test account before each test."""
        self.account = Account('user123', 10000.0)
    
    def test_profit_loss_no_transactions(self):
        """Test profit/loss with no buying/selling transactions."""
        self.assertEqual(self.account.calculate_profit_loss(), 0.0)
    
    def test_profit_loss_after_deposit(self):
        """Test profit/loss after deposit."""
        self.account.deposit(5000.0)
        self.assertEqual(self.account.calculate_profit_loss(), 5000.0)
    
    def test_profit_loss_after_withdrawal(self):
        """Test profit/loss after withdrawal."""
        self.account.withdraw(2000.0)
        self.assertEqual(self.account.calculate_profit_loss(), -2000.0)
    
    def test_profit_loss_with_holdings(self):
        """Test profit/loss with stock holdings at same value."""
        self.account.buy_shares('AAPL', 10)
        profit_loss = self.account.calculate_profit_loss()
        self.assertEqual(profit_loss, 0.0)


class TestGetHoldings(unittest.TestCase):
    """Test cases for get_holdings method."""
    
    def setUp(self):
        """Set up test account before each test."""
        self.account = Account('user123', 10000.0)
    
    def test_get_holdings_empty(self):
        """Test getting holdings when no shares are owned."""
        holdings = self.account.get_holdings()
        self.assertEqual(holdings, {})
    
    def test_get_holdings_with_shares(self):
        """Test getting holdings with shares owned."""
        self.account.buy_shares('AAPL', 10)
        self.account.buy_shares('TSLA', 5)
        holdings = self.account.get_holdings()
        self.assertEqual(holdings['AAPL'], 10)
        self.assertEqual(holdings['TSLA'], 5)
    
    def test_get_holdings_returns_copy(self):
        """Test that get_holdings returns a copy, not reference."""
        self.account.buy_shares('AAPL', 10)
        holdings = self.account.get_holdings()
        holdings['AAPL'] = 999
        self.assertEqual(self.account.holdings['AAPL'], 10)


class TestGetTransactionHistory(unittest.TestCase):
    """Test cases for get_transaction_history method."""
    
    def setUp(self):
        """Set up test account before each test."""
        self.account = Account('user123', 10000.0)
    
    def test_get_transaction_history_initial(self):
        """Test getting transaction history after initialization."""
        history = self.account.get_transaction_history()
        self.assertEqual(len(history), 1)
        self.assertEqual(history[0]['type'], 'DEPOSIT')
    
    def test_get_transaction_history_multiple_transactions(self):
        """Test getting transaction history with multiple transactions."""
        self.account.deposit(5000.0)