<a href="https://github.com/BoyanGirginov/BoyanGirginov/blob/main/knot.py"><img src="knot.svg" width="100%" alt="Boyan Girginov • Financial data visualization. A trefoil knot with 61 strands drawn in Python."></a>

I’m **Bobby**. I used to manage five mutual funds. Today I lead data and content at **Leverage Shares** and make graphics for [**Visual Capitalist**](https://www.visualcapitalist.com/author/boyan-girginov/).

[LinkedIn](https://www.linkedin.com/in/boyangirginov/) · [X](https://x.com/Boyan_Girginov) · [Market videos](https://www.instagram.com/marketdataviz/) · [Tableau](https://public.tableau.com/app/profile/boyan.girginov/vizzes) · [Flourish](https://app.flourish.studio/@boyan.girginov1)

### Inside the knot

The knot turns [Berkshire Hathaway’s 1965–2025 returns](https://www.visualcapitalist.com/warren-buffett-vs-the-sp-500-growth-of-100-1965-2025/) into 61 strands. Berkshire beat the S&P 500 in 40 periods (mint). The index won the other 21 (cyan). Brighter strands mark wider gaps.

**2008 is mint.** Berkshire lost 31.8% and still beat the index by 5.2 percentage points.

[Python source](knot.py) · [Returns CSV](returns.csv) · [Method and sources](METHODS.md)

<details>
<summary>🐇 <strong>Follow the white rabbit</strong></summary>

Run the knot in your terminal with Git and Python 3.9 or later. Pick a year from 1965 to 2025, or omit `--year 2008` to cycle through all 61 periods.

```sh
git clone https://github.com/BoyanGirginov/BoyanGirginov.git
cd BoyanGirginov
python knot.py --year 2008
```

Press `Ctrl+C` to exit.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/BoyanGirginov/BoyanGirginov/output/github-snake-dark.svg">
  <img src="https://raw.githubusercontent.com/BoyanGirginov/BoyanGirginov/output/github-snake.svg" width="100%" alt="A snake winding through my GitHub contribution graph.">
</picture>

</details>
