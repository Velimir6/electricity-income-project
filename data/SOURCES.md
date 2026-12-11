# Data sources and attribution

Data retrieved December 11, 2026. The two measurements come from separate publishers. The World Bank economy directory is supplementary metadata from the same publisher as the income series.

| File | Publisher and dataset | Use |
| --- | --- | --- |
| ember.csv.gz | [Ember Yearly Electricity Data](https://ember-energy.org/data/yearly-electricity-data/) | Domestic total and combined wind and solar generation, TWh. Audits the published wind and solar share. |
| gdp.json.gz | [World Bank World Development Indicators](https://data.worldbank.org/indicator/NY.GDP.PCAP.PP.KD) | GDP per capita, PPP, constant 2021 international dollars, indicator NY.GDP.PCAP.PP.KD, source 2. |
| countries.json.gz | [World Bank economy metadata API](https://api.worldbank.org/v2/country?format=json&per_page=400) | Distinguishes aggregate groups and economies, assigns World Bank regions. |

The compressed snapshots preserve the source bytes. The manifest contains the direct URLs, source byte sizes and SHA-256 digests. The analysis filters years and series, removes aggregates and joins tables. Its calculations and interpretation are independent of the publishers.

Credit Ember (CC BY 4.0) and World Bank, World Development Indicators (CC BY 4.0, subject to [World Bank dataset terms](https://www.worldbank.org/ext/en/legal/terms-conditions/datasets)). [CC BY 4.0 license](https://creativecommons.org/licenses/by/4.0/).
