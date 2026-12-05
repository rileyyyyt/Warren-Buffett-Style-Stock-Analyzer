import yfinance as yf
from numpy import nan, isnan
import pandas as pd


# Ensures that market cap is displayed as a shortened value by the thousands, millions, etc.
def clean_market_cap(ticker):
    market_cap = ticker.info['marketCap']
    for unit, size in (("T", 1e12), ("B", 1e9), ("M", 1e6), ("K", 1e3)):
        if market_cap >= size:
            return f"{market_cap / size:.2f}{unit}"

# Non Diluted Market Cap is standard, all outstanding shares * share price
def price_to_sales_ratio(ticker):
    meets = False
    market_cap = ticker.info['nonDilutedMarketCap']
    revenue = ticker.info['totalRevenue']
    price_to_sales = market_cap / revenue
    if price_to_sales < 2:
        meets = True
    return price_to_sales, meets

# Price to total assets
def price_to_book_ratio(ticker):
    meets = False
    price_to_book = ticker.info['priceToBook']
    if price_to_book < 1.5:
        meets = True
    return price_to_book, meets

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
        return 'Company has no current assets or is a bank.'
    debt_vs_assets = long_term_debt / current_assets
    if debt_vs_assets < 1:
        meets = True
    return debt_vs_assets, meets

def current_ratio(ticker):
    meets = False
    current_date = ticker.balancesheet.columns[0]
    current_balance_sheet_column = ticker.balancesheet[current_date]
    # Banks do not report current assets or liabilities normally, only total assets and liabilities
    current_assets = current_balance_sheet_column.get('Current Assets', nan)
    current_liabilities = current_balance_sheet_column.get('Current Liabilities', nan)
    # Error check
    if isnan(current_assets) or current_assets == 0:
        return 'Company has no current assets or is a bank'
    if isnan(current_liabilities) or current_liabilities == 0:
        return 'Company has no current liabilities or is a bank'
    assets_to_liabilities = current_assets / current_liabilities
    if assets_to_liabilities > 1.5:
        meets = True
    return assets_to_liabilities, meets

# Yahoo Finance only displays 4 years worth of financial data, the rest is behind paywall
# There are 5 total columns of data (5 years), but one column doesn't have data
def eps_growth_5yr(ticker):
    meets = False
    # Get EPS from first and last column
    current_date = current_date = ticker.financials.columns[0]
    current_eps = ticker.financials[current_date]['Basic EPS']
    furthest_date = ticker.financials.columns[-1]
    furthest_eps = ticker.financials[furthest_date]['Basic EPS']
    # If current year's EPS isn't displayed, make most recent EPS second column
    if isnan(current_eps):
        current_date = ticker.financials.columns[1]
        current_eps = ticker.financials[current_date]['Basic EPS']
    # If last EPS isn't displayed, make last EPS second column
    if isnan(furthest_eps):
        furthest_date = ticker.financials.columns[-2]
        furthest_eps = ticker.financials[furthest_date]['Basic EPS']
    eps_growth = (current_eps - furthest_eps) / abs(furthest_eps) * 100
    if eps_growth > 10:
        meets = True
    return eps_growth, meets

# Display Profit Margins as a percentage
def net_profit_margin(ticker):
    meets = False
    profit_margins = ticker.info['profitMargins'] * 100
    if profit_margins > 10:
        meets = True
    return profit_margins, meets
