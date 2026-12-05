import yfinance as yf
from pandas import to_datetime
import matplotlib.pyplot as plt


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
    prices_dates = to_datetime(ticker.history(period=time_frame).index)

    volume_data = ticker.history(period=time_frame)['Volume']
    volume_dates = to_datetime(ticker.history(period=time_frame).index)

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