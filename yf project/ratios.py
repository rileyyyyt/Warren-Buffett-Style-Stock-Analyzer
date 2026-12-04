import yfinance as yf
import numpy as np
import matplotlib.pyplot as plt
import pandas as pd


# Ensures that market cap is displayed as a shortened value by the thousands, millions, etc.
def clean_market_cap(ticker):
    market_cap = ticker.info['marketCap']
    for unit, size in (("T", 1e12), ("B", 1e9), ("M", 1e6), ("K", 1e3)):
        if market_cap >= size:
            return f"{market_cap / size:.2f}{unit}"

# Non Diluted Market Cap is standard, all outstanding shares * share price
def price_to_sales_ratio(ticker):
    market_cap = ticker.info['nonDilutedMarketCap']
    revenue = ticker.info['totalRevenue']
    return market_cap / revenue

# Price to total assets
def price_to_book_ratio(ticker):
    return ticker.info['priceToBook']

# Using total debt including lease obligations, not just long-term debt
# Stockholders Equity is Total Assets - Total Liabilities
# Calculates how much debt can be paid through stocks
def debt_to_equity_ratio(ticker):
    current_date = ticker.balancesheet.columns[0]
    debt = ticker.balancesheet[current_date]['Total Debt']
    equity = ticker.balancesheet[current_date]['Stockholders Equity']
    return debt / equity

# Current Assets are short-term assets
def long_term_debt_vs_current_assets(ticker):
    current_date = ticker.balancesheet.columns[0]
    current_balance_sheet_column = ticker.balancesheet[current_date]
    # Banks do not report current assets normally, only total assets
    long_term_debt = ticker.balancesheet[current_date]['Long Term Debt']
    current_assets = current_balance_sheet_column.get('Current Assets', np.nan)
    # Error check
    if np.isnan(current_assets) or current_assets == 0:
        return 'Company has no current assets or is a bank.'
    return f'{long_term_debt / current_assets:.4f}'

def current_ratio(ticker):
    current_date = ticker.balancesheet.columns[0]
    current_balance_sheet_column = ticker.balancesheet[current_date]
    # Banks do not report current assets or liabilities normally, only total assets and liabilities
    current_assets = current_balance_sheet_column.get('Current Assets', np.nan)
    current_liabilities = current_balance_sheet_column.get('Current Liabilities', np.nan)
    # Error check
    if np.isnan(current_assets) or current_assets == 0:
        return 'Company has no current assets or is a bank'
    if np.isnan(current_liabilities) or current_liabilities == 0:
        return 'Company has no current liabilities or is a bank'
    return f'{current_assets / current_liabilities:.4f}'

# Yahoo Finance only displays 4 years worth of financial data, the rest is behind paywall
# There are 5 total columns of data (5 years), but one column doesn't have data
def eps_growth_5yr(ticker):
    # Get EPS from first and last column
    current_date = current_date = ticker.financials.columns[0]
    current_eps = ticker.financials[current_date]['Basic EPS']
    furthest_date = ticker.financials.columns[-1]
    furthest_eps = ticker.financials[furthest_date]['Basic EPS']
    # If current year's EPS isn't displayed, make most recent EPS second column
    if np.isnan(current_eps):
        current_date = ticker.financials.columns[1]
        current_eps = ticker.financials[current_date]['Basic EPS']
    # If last EPS isn't displayed, make last EPS second column
    if np.isnan(furthest_eps):
        furthest_date = ticker.financials.columns[-2]
        furthest_eps = ticker.financials[furthest_date]['Basic EPS']
    return (current_eps - furthest_eps) / abs(furthest_eps) * 100

# Display Profit Margins as a percentage
def net_profit_margin(ticker):
    return ticker.info['profitMargins'] * 100

def price_change_percentage(ticker, time_frame):
    price_color = 'black'
    current_date = ticker.history(period=time_frame).index[-2]
    furthest_date = ticker.history(period=time_frame).index[0]
    close_prices = ticker.history(period=time_frame)['Close']
    percentage = ((close_prices[current_date] - close_prices[furthest_date]) / close_prices[furthest_date]) * 100
    # Color of percentage should be displayed in graph based on if it's positive or negative
    if percentage > 0.0:
        price_color = 'green'
    else:
        price_color = 'red'
    return f'{percentage:.2f}%', price_color

# Graph the historical prices
def ticker_charts(ticker, name, time_frame):
    # Get data for plotting
    close_prices = ticker.history(period=time_frame)['Close']
    prices_dates = pd.to_datetime(ticker.history(period=time_frame).index)

    volume_data = ticker.history(period=time_frame)['Volume']
    volume_dates = pd.to_datetime(ticker.history(period=time_frame).index)

    percentage, price_color = price_change_percentage(ticker, time_frame)

    # Configure price graph
    figure, (axis1, axis2) = plt.subplots(2, 1, figsize=(9, 5))
    axis1.plot(prices_dates, close_prices, color=price_color)
    axis1.set_xlabel('Date')
    axis1.set_ylabel('Close Price ($)')
    axis1.set_title(f'{name} Close Price Chart ({time_frame})')
    axis1.text(0.02, 0.90, f'{time_frame} change:\n{percentage}', color=price_color, fontsize=10, transform=axis1.transAxes, va='top', bbox=dict(boxstyle='round,pad=0.4', facecolor='white', edgecolor='black', alpha=0.85))
    axis1.grid()

    # Configure volume graph
    axis2.plot(volume_dates, volume_data, color=price_color)
    axis2.set_xlabel('Date')
    axis2.set_ylabel('Volume')
    axis2.set_title(f'{name} Volume Chart ({time_frame})')
    axis2.grid()

    plt.gcf().autofmt_xdate()
    plt.show()
    return

def main():
    pd.set_option('display.max_rows', None)
    while True:
        company = str(input("Please input the ticker symbol of the stock that you wish to screen: "))
        ticker = yf.Ticker(company)

        # Check if input is a ticker symbol
        name = ticker.info.get('quoteType', None)
        if name == None:
            print(f'{company.upper()} is not a valid ticker. Please enter a valid stock ticker symbol.\n')
        # Check if ticker symbol represents an ETF
        if ticker.info['quoteType'] == "ETF":
            print(f'\n{company.upper()} is an ETF, please enter a stock ticker symbol.\n')
            continue            

        # Call and print all the ratios
        print(f'\n{company.upper()}: {name}')
        print(f'Market Cap: {clean_market_cap(ticker)}\n')
        print(f'Price to sales ratio: {price_to_sales_ratio(ticker):.4f}')
        print(f'Price to book ratio: {price_to_book_ratio(ticker):.4f}')
        print(f'Debt to equity ratio: {debt_to_equity_ratio(ticker):.4f}')
        print(f'Long term debt vs current assets: {long_term_debt_vs_current_assets(ticker)}')
        print(f'Current assets to liabilities ratio: {current_ratio(ticker)}')
        print(f'5 year EPS Growth Rate: {eps_growth_5yr(ticker):.2f}%')
        print(f'Profit margins: {net_profit_margin(ticker):.2f}%\n')

        # Display the graph based on user input
        while True:
            time_frame = str(input("Please input the time frame that wish to see the close price chart in (5d, 1mo, 3mo, 6mo, 1y, 3y, 5y, 10y, ytd, max): "))
            time_periods = ['5d', '1mo', '3mo', '6mo', '1y', '3y', '5y', '10y', 'ytd', 'max']
            if time_frame not in time_periods:
                print(f'\n{time_frame} is not a valid time frame. Please enter a valid time frame.\n')
                continue
            ticker_charts(ticker, name, time_frame)
            break

        # Ask user if they want to screen another stock
        while True:
            decision = str(input("Do you wish to screen another stock? (y/n) "))
            choices = ['y', 'n']
            if decision in choices:
                break
            else:
                print('Select a valid choice.')
                continue
        if decision == 'n':
            print('Ending stock screener.')
            break     
    

if __name__ == "__main__":
    main()