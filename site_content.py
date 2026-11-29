"""
Hand-written content for the per-item price pages (/prices/<id>).

build_pages.py combines this with the latest FRED data every Sunday.
Edit the text here freely; the numbers on each page come from the data.

Fields per item:
  slug_title   H1 / page title, e.g. "Egg Prices"
  per          what one unit of the price means, for sentences ("per dozen")
  intro        1 paragraph shown under the price panel
  drivers      list of paragraphs: what moves the price
  seasonal     1 paragraph: when prices tend to move
  tips         list of short money-saving tips
  data_note    1 paragraph: what exactly the number measures
  source       "BLS" or "EIA"
"""

CONTENT = {
    "eggs": {
        "slug_title": "Egg Prices",
        "per": "per dozen",
        "intro": "Eggs are the item that launched this whole site. The number above is the U.S. city "
                 "average retail price for a dozen Grade A large eggs, the same figure economists and "
                 "reporters use when they talk about egg inflation.",
        "drivers": [
            "The biggest swing factor is bird flu. Since 2022, outbreaks of highly pathogenic avian "
            "influenza (HPAI) have forced farms to cull tens of millions of laying hens. A laying flock "
            "takes months to rebuild, so when a large outbreak hits, supply drops quickly and prices can "
            "double or triple before the flock recovers.",
            "Feed is the next biggest cost. Laying hens eat mostly corn and soybean meal, so higher grain "
            "prices push egg prices up with a lag. Labor, energy, packaging and transport add to the "
            "total, and state rules that require cage-free eggs have raised production costs in some "
            "markets.",
        ],
        "seasonal": "Demand is highest in the weeks before Easter and during holiday baking season in "
                    "November and December. Bird flu also tends to spread more during spring and fall "
                    "migration, when wild birds pass over farms, so those are the months to watch for "
                    "sudden jumps.",
        "tips": [
            "Store brands are usually the same Grade A eggs for less money.",
            "Medium eggs often cost less per egg than large, and most recipes won't notice.",
            "Unopened eggs keep 3 to 5 weeks in the fridge, so buying when prices dip is safe.",
            "Warehouse clubs often sell 18- and 24-packs at a lower price per egg.",
        ],
        "data_note": "This is the BLS average price for Grade A large eggs, per dozen, across U.S. cities "
                     "(FRED series APU0000708111). BLS collects it monthly as part of the Consumer Price "
                     "Index survey, so it changes once a month.",
        "source": "BLS",
    },
    "milk": {
        "slug_title": "Milk Prices",
        "per": "per gallon",
        "intro": "Milk is one of the most-bought items in American grocery carts, which makes its price a "
                 "quiet but constant line on the receipt. The number above is the U.S. city average "
                 "retail price for a gallon of whole milk.",
        "drivers": [
            "What dairy farmers are paid sets the floor. Federal Milk Marketing Orders set minimum prices "
            "for raw milk based on the wholesale value of cheese, butter and powdered milk, so when those "
            "markets rise, the cost of fluid milk follows.",
            "Feed, fuel and labor are the main costs on the farm side. Milk is heavy and has to stay cold "
            "the whole way to the store, so diesel prices and refrigerated trucking also show up in what "
            "you pay. Herd size matters too: when farms shrink their herds, supply tightens.",
        ],
        "seasonal": "Cows produce the most milk in spring, a stretch the industry calls the spring flush, "
                    "which tends to ease prices. Production dips in the heat of summer, and demand picks "
                    "up when school starts in the fall.",
        "tips": [
            "Store-brand milk is often produced at the same regional dairies as name brands.",
            "Gallons almost always cost less per ounce than half-gallons.",
            "Check the sell-by date and buy the freshest jug; it lasts longer at home.",
            "Grocery stores often price milk low to get you in the door, so compare stores.",
        ],
        "data_note": "This is the BLS average price for fresh, fortified whole milk, per gallon, across "
                     "U.S. cities (FRED series APU0000709112). It is collected monthly as part of the "
                     "Consumer Price Index survey.",
        "source": "BLS",
    },
    "butter": {
        "slug_title": "Butter Prices",
        "per": "per pound",
        "intro": "Butter has gone from pantry staple to occasional splurge for a lot of households. The "
                 "number above is the U.S. city average retail price for a pound of salted Grade AA "
                 "butter in sticks.",
        "drivers": [
            "Retail butter tracks the wholesale butter market, which trades on the Chicago Mercantile "
            "Exchange. Wholesale prices depend on how much butterfat is available, and that butterfat is "
            "also wanted for cream, ice cream and cheese, so butter competes with other dairy products "
            "for the same supply.",
            "How much butter sits in cold storage matters as well. When stocks run low going into the "
            "holidays, wholesale prices climb and stores pass that along. Feed costs and herd size affect "
            "butter the same way they affect milk.",
        ],
        "seasonal": "Butter demand peaks with holiday baking from October through December, and prices "
                    "often rise heading into the season. Stores also run their deepest butter sales "
                    "around Thanksgiving and Christmas to draw in shoppers, so the shelf price and the "
                    "sale price can move in opposite directions.",
        "tips": [
            "Butter freezes well for months, so stock up during holiday sales.",
            "Store-brand butter is usually the same Grade AA product.",
            "For baking, salted and unsalted are often interchangeable; buy whichever is cheaper.",
            "Warehouse clubs sell multi-pound packs at a lower price per pound.",
        ],
        "data_note": "This is the BLS average price for salted Grade AA stick butter, per pound, across "
                     "U.S. cities (FRED series APU0000FS1101). It is collected monthly as part of the "
                     "Consumer Price Index survey.",
        "source": "BLS",
    },
    "bread": {
        "slug_title": "Bread Prices",
        "per": "per loaf",
        "intro": "A loaf of white sandwich bread is about as basic as groceries get, which is exactly why "
                 "people notice when it creeps up. The number above is the U.S. city average retail "
                 "price for a loaf of white pan bread.",
        "drivers": [
            "Wheat is a surprisingly small part of what you pay. Most of the price of a loaf goes to "
            "labor, energy for the ovens, packaging, trucking and the store's own costs. That is why "
            "bread prices tend to rise steadily even in years when wheat gets cheaper.",
            "Big jumps in wheat prices, like the spike after Russia's invasion of Ukraine in 2022, do "
            "eventually reach the shelf, but slowly and only partly. Bread prices also rarely come back "
            "down once they rise, because the other costs keep climbing.",
        ],
        "seasonal": "Bread has little seasonal pattern. Prices change mostly when bakeries reset their "
                    "wholesale prices, often once or twice a year, so the number tends to move in small "
                    "steps rather than week to week.",
        "tips": [
            "Store-brand sandwich bread is often baked by the same large bakeries as name brands.",
            "Bread freezes well; buy two when it's on sale and freeze one.",
            "Bakery outlet and day-old stores sell the same loaves for much less.",
            "Price per ounce matters: some loaves have quietly shrunk to 16 or 18 ounces.",
        ],
        "data_note": "BLS reports the average price of white pan bread per pound across U.S. cities (FRED "
                     "series APU0000702111). We multiply it by 1.25 to show the price of a typical "
                     "20-ounce loaf. It is collected monthly as part of the Consumer Price Index survey.",
        "source": "BLS",
    },
    "beef": {
        "slug_title": "Ground Beef Prices",
        "per": "per pound",
        "intro": "Ground beef is the most popular way Americans buy beef, and lately one of the more "
                 "painful lines on the receipt. The number above is the U.S. city average retail price "
                 "for a pound of 100% ground beef.",
        "drivers": [
            "The cattle cycle drives beef prices. Ranchers sold off large parts of their herds during the "
            "droughts of 2021 through 2023, which pushed the U.S. cattle herd to its smallest size in "
            "decades. Rebuilding takes years, because a heifer kept for breeding takes about two years to "
            "produce a calf that is ready for market.",
            "With fewer cattle, beef costs more at every step, from the feedlot to the packing plant to "
            "the store. Feed costs, drought conditions on pasture, and the price of imported lean beef "
            "that gets blended into ground beef all play a part.",
        ],
        "seasonal": "Ground beef demand rises in summer grilling season, from Memorial Day through Labor "
                    "Day, and prices often firm up then. Late fall and winter are usually calmer, with "
                    "more sales on bulk packs.",
        "tips": [
            "Family packs of 3 pounds or more usually cost less per pound; freeze what you won't use.",
            "Fattier blends like 80/20 cost less than 93/7; drain the fat after browning.",
            "Mixing in beans, lentils or mushrooms stretches a pound further in tacos and sauces.",
            "Check the markdown section for beef near its sell-by date and freeze it the same day.",
        ],
        "data_note": "This is the BLS average price for 100% ground beef, per pound, across U.S. cities "
                     "(FRED series APU0000703112). It is collected monthly as part of the Consumer Price "
                     "Index survey.",
        "source": "BLS",
    },
    "chicken": {
        "slug_title": "Chicken Breast Prices",
        "per": "per pound",
        "intro": "Chicken is the most-eaten meat in the U.S., and boneless breast is its most popular cut. "
                 "The number above is the U.S. city average retail price for a pound of boneless chicken "
                 "breast.",
        "drivers": [
            "Chicken is the fastest meat to raise; a broiler goes from hatch to market in about six to "
            "seven weeks. That lets producers adjust supply quickly, so chicken prices usually move less "
            "dramatically than beef or eggs.",
            "Feed is the largest cost, so corn and soybean prices matter. Demand from restaurants and "
            "fast-food chains competes with grocery stores for the same breast meat, and when beef gets "
            "expensive, more shoppers switch to chicken, which pushes its price up too.",
        ],
        "seasonal": "Breast meat tends to be cheapest in late fall and winter, when holiday tables feature "
                    "turkey and ham. Prices often rise in spring and summer as grilling and restaurant "
                    "demand pick up.",
        "tips": [
            "Bone-in breasts and whole chickens cost much less per pound than boneless breast.",
            "Thighs are usually cheaper than breasts and harder to overcook.",
            "Large value packs and frozen bags often cost less per pound.",
            "Rotisserie chickens are sometimes priced below the cost of a raw bird.",
        ],
        "data_note": "This is the BLS average price for boneless chicken breast, per pound, across U.S. "
                     "cities (FRED series APU0000FF1101). It is collected monthly as part of the Consumer "
                     "Price Index survey.",
        "source": "BLS",
    },
    "bacon": {
        "slug_title": "Bacon Prices",
        "per": "per pound",
        "intro": "Bacon is breakfast, BLTs and the reason a lot of people can't go vegetarian. The number "
                 "above is the U.S. city average retail price for a pound of sliced bacon.",
        "drivers": [
            "Bacon comes from pork bellies, so its price follows the hog market and especially belly "
            "prices, which swing more than the rest of the pig. When processors have fewer hogs, or when "
            "demand for bellies jumps, bacon gets expensive fast.",
            "Feed costs, disease in hog herds, and export demand for U.S. pork all affect supply. State "
            "animal-housing rules, such as California's Proposition 12, have also raised costs for "
            "pork sold in those markets.",
        ],
        "seasonal": "Belly prices usually rise in late spring and summer, when restaurants and shoppers "
                    "buy more bacon for BLTs and burgers. They often ease in the fall and winter.",
        "tips": [
            "Store-brand and end-and-piece bacon cost much less and taste the same once cooked.",
            "Bacon freezes well for a few months; buy extra on sale.",
            "Thick-cut packs often weigh less than regular packs at the same price; check the weight.",
            "Cook the whole pack at once in the oven and freeze the strips for quick use.",
        ],
        "data_note": "This is the BLS average price for sliced bacon, per pound, across U.S. cities (FRED "
                     "series APU0000704111). It is collected monthly as part of the Consumer Price Index "
                     "survey.",
        "source": "BLS",
    },
    "coffee": {
        "slug_title": "Coffee Prices",
        "per": "per pound",
        "intro": "For a lot of people, coffee is the one grocery item that isn't optional. The number "
                 "above is the U.S. city average retail price for a pound of 100% ground roast coffee.",
        "drivers": [
            "Almost all coffee sold in the U.S. is imported, so retail prices follow the global futures "
            "markets for arabica and robusta beans. Weather in the biggest growing countries matters "
            "most: frost or drought in Brazil, or a poor harvest in Vietnam, can send bean prices "
            "sharply higher.",
            "Shipping costs, the value of the dollar, and trade policy, including tariffs on imported "
            "coffee, also feed into the price. Roasters usually buy beans months ahead, so changes in the "
            "bean market take several months to reach the shelf, and they come down more slowly than "
            "they go up.",
        ],
        "seasonal": "Coffee has no strong seasonal pattern at the store. The months to watch are Brazil's "
                    "winter, roughly June through August, when frost can damage the next year's crop and "
                    "move futures prices.",
        "tips": [
            "Whole bean coffee is often cheaper per pound than ground; a basic grinder pays for itself.",
            "Large cans and bags usually cost less per pound than 10- or 12-ounce bags.",
            "Store brands are often roasted by the same companies as national brands.",
            "Brewing at home costs a fraction of a café drink, even at today's prices.",
        ],
        "data_note": "This is the BLS average price for 100% ground roast coffee, all sizes, per pound, "
                     "across U.S. cities (FRED series APU0000717311). It is collected monthly as part of "
                     "the Consumer Price Index survey.",
        "source": "BLS",
    },
    "oj": {
        "slug_title": "Orange Juice Prices",
        "per": "per 16 ounces",
        "intro": "Orange juice has had a rough few years, and its price shows it. The number above is the "
                 "U.S. city average retail price of frozen orange juice concentrate, per 16 ounces.",
        "drivers": [
            "Florida's orange crop has collapsed. Citrus greening, a bacterial disease spread by an "
            "insect, has infected groves across the state for nearly two decades, and hurricanes have "
            "added to the damage. Florida now grows a small fraction of the oranges it did in the "
            "early 2000s.",
            "With less Florida juice, the U.S. relies more on imports, mostly from Brazil, so weather and "
            "crop disease there now set much of the price. Orange juice concentrate also trades as a "
            "futures contract, and those prices reached record highs in 2024.",
        ],
        "seasonal": "Hurricane season, from June through November, is the biggest risk for Florida groves. "
                    "Harvest forecasts released during the season can move prices quickly.",
        "tips": [
            "Frozen concentrate usually costs less per serving than ready-to-drink cartons.",
            "Store-brand juice often comes from the same processors as name brands.",
            "Whole oranges can be cheaper than juice in winter, when citrus is in season.",
            "Compare price per ounce; many cartons have shrunk from 64 to 52 ounces.",
        ],
        "data_note": "This is the BLS average price for frozen orange juice concentrate, per 16 ounces, "
                     "across U.S. cities (FRED series APU0000713111). It is collected monthly as part of "
                     "the Consumer Price Index survey.",
        "source": "BLS",
    },
    "gas": {
        "slug_title": "Gas Prices",
        "per": "per gallon",
        "intro": "Gas is the price everyone sees on a giant sign on the way to the grocery store. The "
                 "number above is the U.S. average retail price for a gallon of regular gasoline, "
                 "updated weekly.",
        "drivers": [
            "Crude oil is the largest part of the price, often around half. When oil prices rise because "
            "of production cuts, conflicts or strong global demand, pump prices follow within a few "
            "weeks.",
            "The rest goes to refining, distribution and marketing, and taxes. The federal gas tax is "
            "18.4 cents a gallon, and state taxes add more, which is a big reason prices vary so much "
            "from state to state. Refinery outages can push regional prices up even when crude is "
            "steady.",
        ],
        "seasonal": "Prices usually climb in spring, when refineries switch to the more expensive summer "
                    "blend required to reduce smog, and stay higher through the summer driving season. "
                    "They tend to ease in the fall after the switch back to winter blend. Hurricanes in "
                    "the Gulf of Mexico can cause sudden spikes.",
        "tips": [
            "Gas apps and maps show nearby prices; a few blocks can save 20 cents a gallon.",
            "Grocery store and warehouse club fuel programs often discount each gallon.",
            "Prices often change midweek; filling up early in the week can help.",
            "Use regular unless your owner's manual says premium is required.",
        ],
        "data_note": "This is the U.S. Energy Information Administration's weekly average retail price for "
                     "regular gasoline, all formulations (FRED series GASREGW). EIA surveys stations "
                     "every Monday, so this number changes every week.",
        "source": "EIA",
    },
    "diesel": {
        "slug_title": "Diesel Prices",
        "per": "per gallon",
        "intro": "Most people never buy diesel, but they pay for it anyway: nearly everything in a grocery "
                 "store arrived on a diesel truck. The number above is the U.S. average retail price for "
                 "a gallon of on-highway diesel, updated weekly.",
        "drivers": [
            "Like gasoline, diesel starts with crude oil. But diesel competes with heating oil and jet "
            "fuel for the same part of each barrel, so tight supplies of those fuels, or low refinery "
            "capacity, can push diesel up even when gas prices are calm.",
            "Diesel carries a higher federal tax than gas, 24.4 cents a gallon. Because trucking, "
            "farming and freight rail run on it, a jump in diesel raises the cost of moving food, and "
            "some of that shows up in grocery prices months later.",
        ],
        "seasonal": "Diesel often rises in winter, when demand for heating oil in the Northeast competes "
                    "for the same supply, and in the fall, when farm harvests and holiday shipping put "
                    "more trucks on the road.",
        "tips": [
            "Truck stop loyalty programs and fleet cards often discount diesel.",
            "Prices vary widely by region; fill up before entering high-tax states.",
            "Steady highway speeds noticeably improve diesel mileage.",
            "Keep tires properly inflated; it's one of the easiest fuel savers.",
        ],
        "data_note": "This is the U.S. Energy Information Administration's weekly average retail price for "
                     "on-highway diesel fuel (FRED series GASDESW). EIA surveys stations every Monday, so "
                     "this number changes every week.",
        "source": "EIA",
    },
}
