# Chapter 2: Literature Review

## 2.1 Measuring Airfares in a Consumer Price Index {ea="c"}

The international *Consumer Price Index Manual* (IMF, ILO, Eurostat, UNECE, OECD, & World Bank, 2020) sets out how statistical offices should define a basket, sample prices and aggregate them. At the lowest level, prices of similar items are combined into elementary indices, and the Manual recommends the Jevons index (the geometric mean of price relatives) for this purpose. Higher-level aggregates are then formed with expenditure weights.

Airfares are difficult under this framework because the same "item," a seat on a route on a given date, is sold at many different prices depending on when it is bought. The Manual's guidance is that a price should represent what consumers actually pay, so a single fare taken from an office on one day per month will understate the variation consumers experience.<!-- full --> It also notes that the purchase date and the travel date need to be handled consistently when prices change with the booking horizon.<!-- /full -->

## 2.2 Online Prices as a Data Source {ea="c"}

Cavallo (2013) collected daily online prices from large supermarkets in Latin America and showed that online data can reproduce official inflation in some countries and reveal problems in others; in Argentina the online index ran well above the official one. The Billion Prices Project (Cavallo & Rigobon, 2016) extended this approach to many countries and retailers, and showed that online prices are available at high frequency, cover the full set of products, and can be collected at low cost. <!-- full -->Both studies also highlighted the limitations: online prices may not match offline prices, the product mix changes over time, and collection must be designed carefully.

The same studies argue that the value of web data lies in its timeliness and completeness rather than in replacing every element of the CPI. <!-- /full -->For airfares, where nearly all sales are online, the online price *is* the transaction price.

<!-- full -->
Using online data raises ethical and legal questions that do not arise with manual collection. Websites publish their crawling rules through the Robots Exclusion Protocol (Koster, Illyes, Zeller, & Sassman, 2022), and terms of service frequently restrict automated access. Statistical offices that use web data therefore prefer agreements with data owners or official interfaces. This study follows that practice by using a documented API rather than scraping pages whose robots.txt files disallow automated access.
<!-- /full -->

## 2.3 Index Methods for Incomplete Data {ea="c"}

A traditional fixed-basket index compares the same items in two periods. Web and scanner data rarely allow this, because items appear and disappear. In the airfare context, a route may have a quote on one departure date and none on the next. If the index simply averaged available prices, it would rise whenever an expensive route happened to be quoted, even though no price had changed.

Multilateral methods solve this problem by using all periods together. Ivancic, Diewert and Fox (2011) showed that chained indices on scanner data can drift badly and adapted the GEKS method to remove this drift. The Time-Product Dummy (TPD) method regresses log prices on product and period dummies, so that each period effect is estimated after controlling for which products happen to be priced. Aizcorbe, Corrado and Doms (2003) showed that such time-dummy methods give the same result as matched-model indices when the panel is balanced. <!-- full -->De Haan and Krsinich (2014) examined how indices built from scanner data should treat quality change when products enter and exit. <!-- /full -->Diewert and Fox (2022) compared the main multilateral methods<!-- full --> and showed that they differ in their exposure to substitution bias when quantity weights respond to prices; TPD remains attractive when, as here, no quantity data is available, because it is simple, transparent and designed for unbalanced panels<!-- /full --><!-- portal -->; TPD suits data without quantities, as here<!-- /portal -->. Eurostat (2022) now provides official guidance on using these methods in the Harmonised Index of Consumer Prices.

## 2.4 Airline Pricing Behavior {ea="c"}

A large literature explains why airfares vary so much. Borenstein and Rose (1994) documented substantial price dispersion on United States routes and linked it to competition and customer segmentation. Gaggero and Piga (2011) studied how fares change as the departure date approaches and related this intertemporal dispersion to market structure. Alderighi, Nicolini and Piga (2015) showed, for a low-cost airline, that fares respond both to the time remaining before departure and to the number of seats still available. Escobari (2012) found that airlines update prices as they learn about demand from advance sales<!-- full -->, and Williams (2022) estimated that dynamic pricing lets airlines reserve seats for late-booking travelers with high willingness to pay<!-- /full -->.

Together, these studies predict three patterns that this project can test: fares should rise as departure approaches, fares should be higher in periods of peak demand, and different carriers should price the same route differently.

## 2.5 Research Gap {ea="c"}

Most evidence on airline pricing comes from the United States and Europe<!-- full -->, and much of it uses data from a single carrier<!-- /full -->. None of the reviewed work builds a price index from online Indian fare data or tests the drivers of Indian fares within a framework designed for official statistics. This project fills that gap by combining index construction and hypothesis testing on the same dataset.
