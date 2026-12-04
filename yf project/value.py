import yfinance as yf
import numpy as np
import csv
import matplotlib.pyplot as plt

data = yf.Ticker("MSFT")


def ticker_info(data):
    # Put variable "data" back in here later
    with open("Company_Info.csv", mode="w", newline="", encoding="utf-8") as f:
        line = csv.writer(f)
        line.writerow(["Key", "Value"])
        for key, value in data.info.items():
            line.writerow([key, value])
    return

def ticker_exp(data):
    print(data.history(period="1mo"))

def main():
    #ticker_info()
    ticker_exp(data)


if __name__ == "__main__":
    main()