import yfinance as yf
import pandas as pd
from financial_ratios import *
from charts import ticker_charts


def main():
    pd.set_option('display.max_rows', None)
    while True:
        company = str(input("Please input the ticker symbol of the stock that you wish to screen: "))
        ticker = yf.Ticker(company)

        # Check if input is a ticker symbol
        ticker_type = ticker.info.get('quoteType', None)
        name = ticker.info.get('displayName')
        if ticker_type == None:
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