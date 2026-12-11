title: How to Calculate Price Changes (Without Getting Fooled by the Numbers)
description: Percent change, year over year, percentage points, and why a 50% drop doesn't undo a 50% rise. A plain-English guide using real egg and gas prices.
date: 2027-01-17
publish: 2027-01-17
---
Every price on this site comes with a percent change. Eggs are down 2.4% from last month. Diesel is up 45% from a year ago. These numbers seem simple, but they can be surprisingly easy to misread, even for people who work with them every day.

Here's a plain-English guide to the math behind price changes, using real numbers from the government data on this site. All of it can be done in a spreadsheet using the data you can download from any of our price pages.

## Percent change: the basic formula

The percent change between two prices is:

**(new price − old price) ÷ old price × 100**

For example, a dozen eggs averaged $2.52 in January 2024 and $4.95 in January 2025. The change is:

(4.95 − 2.52) ÷ 2.52 × 100 = **+96%**

So egg prices nearly doubled in a year.

In a spreadsheet, if the old price is in cell B2 and the new price in B3, the formula is `=(B3-B2)/B2`, formatted as a percentage.

## Why a 50% drop doesn't undo a 50% rise

This is the most common mistake people make with percent changes. Percent changes are measured from different starting points, so they don't cancel out.

Eggs hit a record $6.23 a dozen in March 2025. By November 2026 they were down to $2.30. That's a drop of:

(2.30 − 6.23) ÷ 6.23 × 100 = **−63%**

Now flip it. To go from $2.30 back up to $6.23, prices would need to rise:

(6.23 − 2.30) ÷ 2.30 × 100 = **+171%**

Same two prices, very different percentages, because each one is measured from a different starting point. A smaller starting number makes the same dollar change look like a bigger percentage.

A simpler example: if something costs $100 and rises 50%, it costs $150. If it then falls 50%, it costs $75, not $100.

## Month over month vs. year over year

You'll see two kinds of comparisons on this site:

- **Month over month** (or week over week for gas) compares the latest price with the one right before it. It shows what's happening now, but it's noisy. One unusual month can make a big swing.
- **Year over year** compares the latest price with the same month a year earlier. It's smoother, and it automatically cancels out normal seasonal patterns, like gas getting expensive every summer.

That's why news reports about inflation usually focus on year-over-year numbers. Comparing June to May tells you about summer driving season. Comparing this June to last June tells you whether gas is actually getting more expensive.

## Watch out for base effects

A year-over-year number depends just as much on last year's price as this year's. If last year's price was unusually high or low, this year's change will look extreme even if nothing unusual is happening now.

In early 2026, egg prices looked like they were collapsing year over year, because they were being compared to the record highs of early 2025. Prices were simply returning to normal, but the year-over-year number made it look dramatic. Statisticians call this a base effect.

## Percent vs. percentage points

When you compare two percentages, the difference is measured in **percentage points**, not percent.

Say inflation goes from 3% to 4%. That's an increase of **1 percentage point**. But as a percent change, it's (4 − 3) ÷ 3 = **33% higher**. Both are correct, but they mean very different things. News stories that mix them up can make a small change sound huge, or a huge change sound small.

## Annualizing a monthly change

Sometimes you'll hear that prices rose "0.5% last month, a 6% annual rate." That's an annualized rate: what would happen if the monthly change repeated for 12 months.

Because changes compound, the correct calculation is:

(1 + 0.005)¹² − 1 = **6.2%**

Multiplying 0.5% by 12 gets you close (6%), but compounding adds a little extra. Be careful with annualized numbers, though. One month's change rarely repeats for a whole year.

## Nominal vs. real prices

The prices on this site are **nominal**, meaning actual dollars at the time. A dollar in 2000 bought more than a dollar does today, so comparing prices across decades can be misleading.

To compare fairly, economists convert old prices into today's dollars using the Consumer Price Index. A **real** price shows whether something got more expensive compared with everything else. For example, a pound of coffee cost $3.54 in 2000 and $4.17 in 2020. In nominal terms, that's a modest increase. In real terms, after adjusting for 20 years of inflation, coffee actually got cheaper over that period.

## Missing data

Sometimes data simply doesn't exist. The Bureau of Labor Statistics did not collect October 2025 prices because of the federal government shutdown. If you download our data, those months are blank.

The honest way to handle a gap is to leave it blank and note it, not to fill in a guess. When a year-over-year comparison needs a missing month, we show "not available" instead of substituting a nearby month. In your own analysis, decide in advance how you'll treat gaps, and say so.

## Try it yourself

Every price page on this site has a **Download the data** button with the full price history since 2000. Open it in Excel or Google Sheets and try calculating month-over-month changes, year-over-year changes, and the biggest drops and rises on record. Start with [eggs](/prices/eggs#data). They have plenty of drama.
