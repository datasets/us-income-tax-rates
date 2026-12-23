The highest US federal income tax rate was 94% in 1944 and 1945. In 2026 and 2027 it is 37%. This dataset gives the lowest and highest rates, the incomes they apply to and the personal exemptions, for every year from 1913 to 2027.

This is a frozen snapshot, made in December 2026. The table it starts from, published by the Internal Revenue Service (IRS), stops at 2018. We added 2019 to 2027 by hand from the IRS's yearly notices.

A top rate is not what high earners paid on average. It applies only to the part of their income above a set amount, and it is worked out before most tax credits. These figures are for income tax only: they leave out payroll taxes, state taxes and the separate rates on capital gains.

## What stands out

- **The top rate was 70% or more for 45 years in a row,** from 1936 to 1980. It was 50% from 1982 to 1986 and 28% from 1988 to 1990, and has been between 31% and 40% since.
- **It used to start at a far higher income.** From 1936 to 1941 it applied only above $5 million, which was about $120 million in today's money in 1936. In 2026 it starts at about $770,000 for a married couple.
- **From 1988 to 1990 it started much lower.** The 28% rate applied above about $30,000 for a couple, or about $84,000 today.
- **The lowest rate has moved too.** It was 6% or less until 1940, rose to 23% in 1944 and 1945, and has been 10% since 2001.
- **In 1913 a single person's first $3,000 was exempt,** about $100,000 in today's money. By 2017 the exemption was $4,050. There has been none since 2018, when the standard deduction became $12,000 for a single person.

## Data

### data/us-income-tax-rates.csv

One row per tax year. The `notes` column says in plain English what is unusual about a year, and `irs_footnotes` gives the numbers of the IRS's own footnotes.

## Caveats

- **The rows change from everyone to couples.** Until 1947 one set of rates covered all taxpayers. From 1948 the figures are for married couples filing jointly. In 2026 the top rate starts at $640,600 for a single person.
- **Some rates include a surcharge or a cut.** The top rates for 1968 to 1970 include a Vietnam War surcharge; without it they were 70%. The rates for 1946 to 1950 are after across-the-board cuts, and before them the top rate was 91%. Several other years are after a credit. Lists that leave these out show different figures.
- **There were limits below the top rate.** From 1944 to 1963 total tax couldn't be more than a set share of income, between 77% and 90%. The rate on earned income, such as wages, was limited to 60% in 1971 and 50% from 1972 to 1981.
- **From 1988 to 1990 some income was taxed at 33%.** This applied to a band of high earners' income, and took back the benefit of the 15% rate and the exemptions. Above the band, the rate went back to 28%. The table shows 28%.
- **Exemptions were cut for people with high incomes** in 1988 to 2009 and 2013 to 2017.
- **Other taxes on income are left out.** These include the wartime victory tax, the alternative minimum tax and, since 2013, a 3.8% tax on high earners' investment income.
- **Taxable income has been defined in different ways,** so the income limits aren't strictly comparable over time. Adjusting for inflation doesn't fix that.
- **We corrected 13 figures in the IRS table.** For 1977 to 1986 it gives the income where the lowest rate starts, not where it ends. For 2001 it gives a single person's limit. For 2016 and 2017 a couple's exemption is misprinted as $8,010, not $8,100. The original figures and our sources are in `archive/corrections.csv`.

## Source and licence

Source: IRS, Statistics of Income, [Historical Table 23](https://www.irs.gov/statistics/soi-tax-stats-historical-table-23), retrieved 23 December 2026. The IRS compiled it from laws, its own reports and earlier tables by other bodies. Figures for 2019 to 2027, and standard deductions from 2018, are from IRS revenue procedures, the latest being [2026-35](https://www.irs.gov/pub/irs-drop/rp-26-35.pdf). The `source` column names the one used for each year. Inflation is the Bureau of Labor Statistics' [consumer price index](https://fred.stlouisfed.org/series/CPIAUCNS), using yearly averages. For 2026 that is January to November.

Licence: public domain in the US. [US law](https://www.law.cornell.edu/uscode/text/17/105) says: "Copyright protection under this title is not available for any work of the United States Government". The IRS hasn't checked this version.

## Upkeep

Frozen: there is no refresh job. The IRS announces the next year's figures each autumn. To add a year, put its line in `archive/additions.csv`, raise `LAST` in `scripts/build.py`, and run `scripts/fetch.py` (it needs `xlrd`) and then `scripts/build.py`. The build stops if a year is missing or the figures don't fit together.
