import yfinance as yf
from numpy import nan, isnan
import pandas as pd


# Ensures that market cap is displayed as a shortened value by the thousands, millions, etc.
def clean_market_cap(ticker):
    market_cap = ticker.info['marketCap']
    for unit, size in (("T", 1e12), ("B", 1e9), ("M", 1e6), ("K", 1e3)):
        if market_cap >= size:
            return f"{market_cap / size:.2f}{unit}"

# Display Gross Margins as a percentage
def gross_margins(ticker):
    meets = False
    gross_margin = ticker.info['grossMargins'] * 100
    if gross_margin > 10:
        meets = True
    return gross_margin, meets

# Yahoo Finance only displays 4 years worth of financial data, the rest is behind paywall
# There are 5 total columns of data (5 years), but one column doesn't have data
def eps_growth_5yr(ticker):
    meets = False
    # Get EPS from first and last column
    current_date = ticker.financials.columns[0]
    current_eps = ticker.financials[current_date].get('Basic EPS', False)
    furthest_date = ticker.financials.columns[-1]
    furthest_eps = ticker.financials[furthest_date].get('Basic EPS', False)
    # EPS sometimes isn't available due to Yahoo Finance updating their data
    if not current_eps:
        return "EPS data is unavailable.", False
    # If current year's EPS isn't displayed, make most recent EPS second column
    if isnan(current_eps):
        current_date = ticker.financials.columns[1]
        current_eps = ticker.financials[current_date]['Basic EPS']
    # If last EPS isn't displayed, make last EPS second column
    if isnan(furthest_eps):
        furthest_date = ticker.financials.columns[-2]
        furthest_eps = ticker.financials[furthest_date]['Basic EPS']
    eps_growth = ((current_eps - furthest_eps) / abs(furthest_eps)) * 100
    if eps_growth > 10:
        meets = True
    return f'{eps_growth/4:.2f}%', meets

# Display Profit Margins as a percentage
def net_profit_margin(ticker):
    meets = False
    current_date = ticker.financials.columns[0]
    net_income = ticker.financials[current_date]['Net Income']
    total_revenue = ticker.info['totalRevenue']
    net_margin = (net_income / total_revenue) * 100
    if net_margin > 20:
        meets = True
    return net_margin, meets

# Using total debt including lease obligations, not just long-term debt
# Stockholders Equity is Total Assets - Total Liabilities
# Calculates how much debt can be paid through stocks
def debt_to_equity_ratio(ticker):
    meets = False
    current_date = ticker.balancesheet.columns[0]
    debt = ticker.balancesheet[current_date]['Total Debt']
    equity = ticker.balancesheet[current_date]['Stockholders Equity']
    debt_to_equity = debt / equity
    if debt_to_equity < 0.5:
        meets = True
    return debt_to_equity, meets

# Percentage of operating income that is interest payouts
def interest_payouts_percentage(ticker):
    meets = False
    current_date = ticker.financials.columns[0]
    interest_expense = ticker.financials[current_date]['Interest Expense']
    operating_income = ticker.financials[current_date].get('Operating Income', False)
    if not operating_income:
        return 'Company does not report operating income.', False
    interest_payouts = (interest_expense / operating_income) * 100
    if interest_payouts < 15:
        meets = True
    return f'{interest_payouts:.2f}%', meets

# Current Assets are short-term assets
def long_term_debt_vs_current_assets(ticker):
    meets = False
    current_date = ticker.balancesheet.columns[0]
    current_balance_sheet_column = ticker.balancesheet[current_date]
    # Banks do not report current assets normally, only total assets
    long_term_debt = ticker.balancesheet[current_date]['Long Term Debt']
    current_assets = current_balance_sheet_column.get('Current Assets', nan)
    # Error check
    if isnan(current_assets) or current_assets == 0:
        return 'Company does not report current assets.', False
    debt_vs_assets = long_term_debt / current_assets
    if debt_vs_assets < 1:
        meets = True
    return f'{debt_vs_assets:.4f}', meets

def capex_percentage(ticker):
    meets = False
    current_date = ticker.cashflow.columns[0]
    capex = ticker.cashflow[current_date].get('Capital Expenditure', False)
    if not capex:
        return 'Company does not report capital expenditure.', False
    net_income = ticker.financials[current_date]['Net Income']
    capex_percent = (capex / net_income) * 100
    if capex_percent < 50:
        meets = True
    return f'{capex_percent:.2f}%', meets

# Sales, marketing, head office, management salaries, etc.
def sga_vs_gross_profit(ticker):
    meets = False
    current_date = ticker.incomestmt.columns[0]
    sga = ticker.incomestmt[current_date]['Selling General And Administration']
    gross_profit = ticker.incomestmt[current_date].get('Gross Profit', False)
    if not gross_profit:
        return 'Company does not report gross profit.', False
    sga_percentage = (sga / gross_profit) * 100
    if sga_percentage < 30:
        meets = True
    return f'{sga_percentage:.2f}%', meets