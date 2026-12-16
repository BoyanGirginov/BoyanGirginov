# How to reproduce the charts

Download [charts.py](charts.py) and [returns.csv](returns.csv) into the same folder. Run the following command with Python 3.9 or later.

```sh
python charts.py
```

The script uses the standard library and writes three SVG files next to the script. It runs offline. Run `python -m unittest -v` in the same folder with [test_charts.py](test_charts.py) to check the data and output.

## Berkshire Hathaway and the S&P 500

I transcribed the two return columns from [Berkshire Hathaway’s 2025 annual report, printed pages 19–20](https://www.berkshirehathaway.com/2025ar/2025ar.pdf#page=23). The first is the change in Berkshire’s per-share market value. The second is the S&P 500 return with dividends reinvested. Both columns use percentage units. A value of 10 means 10%.

For each period I subtract the index return from Berkshire’s return. A blue bar means Berkshire led. An orange bar means the index led. Each bar starts at zero. In 2008, the difference was −31.8% minus −37.0%, or **+5.2 percentage points**.

The first two periods ended in September. The 1967 period covers the next 15 months through December. The remaining rows are calendar years. I keep the periods as reported and give each one equal weight when counting wins.

| Periods | Berkshire led | S&P 500 led | Total |
| --- | ---: | ---: | ---: |
| Index fell | 11 | 2 | 13 |
| Index rose | 29 | 19 | 48 |
| All periods | 40 | 21 | 61 |

Berkshire trailed in two falling markets, 1974 and 1990. Winning more periods says nothing about the size of each win. For the cumulative comparison, see [how a $100 investment grew over the full span](https://www.visualcapitalist.com/warren-buffett-vs-the-sp-500-growth-of-100-1965-2025/).

## U.S. household wealth

I added the two wealthiest groups in my [U.S. wealth distribution table](https://www.visualcapitalist.com/americas-wealth-distribution-1989-2025/). The richest 0.1% and the next 0.9% held 8.6% and 14.2% of net worth in Q3 1989, compared with 14.5% and 17.4% in Q4 2025. Together their share rose from 22.8% to 31.9%. Each ring represents all U.S. household net worth in that quarter.

## Bank assets

I took the top five entries in my [ranking of 50 global banks](https://www.visualcapitalist.com/ranked-the-worlds-50-largest-banks-by-assets/), based on CompaniesMarketCap figures available on April 15, 2026. Bars start at zero and show total assets in trillions of U.S. dollars. The orange bars represent Chinese banks and the dark bar represents a U.S. bank. The labels use rounded figures from the table.
