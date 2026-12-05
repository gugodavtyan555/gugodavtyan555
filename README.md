# Value Betting Scanner

Ավտոմատ սկաներ, որը **Pinnacle**-ի գործակիցները համարում է «sharp» չափանիշ, հանում է մարժան (vig), հաշվում իրական հավանականությունները և համեմատում մյուս բուկմեյքերների հետ։ Եթե Value ≥ **+3%**՝ հաշվում է **Quarter-Kelly** խաղադրույքի չափը և ուղարկում Telegram։

## Ինչպես է աշխատում
1. [The Odds API](https://the-odds-api.com)-ից վերցնում է գործակիցները (`regions=eu`, `h2h`; Pinnacle eu-ում է)։
2. Pinnacle-ի գործակիցներից հանում է vig-ը (համամասնական նորմալացում) → true probability։
3. `Value = true_p × odds − 1`։ Ազդանշան, եթե `3% ≤ Value ≤ 25%` (չափազանց մեծ արժեքը սովորաբար հնացած/սխալ գիծ է)։
4. `Stake = bankroll × min(¼ × Kelly, 5%)`, որտեղ `Kelly = (p·odds − 1)/(odds − 1)`։
5. Նույն ազդանշանը 24 ժամում կրկնակի չի ուղարկվում (state՝ GitHub Actions cache-ում)։

## Կարգավորում
1. **Fork / push** այս ռեպոն GitHub։
2. **Odds API key**՝ the-odds-api.com-ում (անվճար պլան՝ 500 credit/ամիս)։
3. **Telegram bot**՝ գրեք [@BotFather](https://t.me/BotFather)-ին `/newbot` → `TELEGRAM_BOT_TOKEN`։ Գրեք բոտին որևէ հաղորդագրություն, բացեք `https://api.telegram.org/bot<TOKEN>/getUpdates` → `chat.id` = `TELEGRAM_CHAT_ID`։
4. Repo → **Settings → Secrets and variables → Actions → Secrets**՝ ավելացրեք.
   `ODDS_API_KEY`, `TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHAT_ID`։
5. (Ըստ ցանկության) **Variables**՝ `BANKROLL` (կանխ. 1000), `SPORTS` (օր.՝ `soccer_epl,basketball_nba`; կանխ. `all`), `MAX_SPORTS` (կանխ. 8), `REGIONS`, `MARKETS` (օր.՝ `h2h,totals`)։
6. **Actions** → *Value Bet Scanner* → **Run workflow**՝ ձեռքով փորձարկման համար։ Հետո աշխատում է ամեն 15 րոպեն մեկ։

> ✅ **Credit-ների խնայողություն.** Կանխադրված՝ `REGIONS=eu`, `MAX_SPORTS=2`, օրական բյուջե `DAILY_CREDIT_BUDGET=15` (≈450/ամիս), որը հավասար բաշխվում է օրվա մեջ։ Վճարովի պլանի դեպքում բարձրացրու բյուջեն։

> ⚠️ **Credit-ների ծախս.** Յուրաքանչյուր հարցում ≈ `regions × markets` credit յուրաքանչյուր սպորտի համար։ 15 րոպեն մեկ աշխատելիս անվճար պլանը արագ կվերջանա. նեղացրեք `SPORTS`/`REGIONS`-ը կամ օգտվեք վճարովի պլանից։ GitHub-ի cron-ը կարող է ուշանալ մի քանի րոպե։

## Լոկալ գործարկում
```bash
pip install -r requirements.txt pytest
export ODDS_API_KEY=... TELEGRAM_BOT_TOKEN=... TELEGRAM_CHAT_ID=...
python scanner.py
pytest -q
```

## Այլ պարամետրեր (env)
`MIN_VALUE=0.03`, `KELLY_FRACTION=0.25`, `MAX_STAKE_PCT=0.05`, `MIN_ODDS=1.3`, `MAX_ODDS=8`, `MAX_VALUE=0.25`, `STATE_FILE`։

## Զգուշացում
Value betting-ը շահույթ չի երաշխավորում. բուկմեյքերները կարող են սահմանափակել հաշիվը։ Խաղացեք պատասխանատու, միայն օրինական հարթակներում։

## Բուքմեյքերների ֆիլտր
Log-ում `Bookmakers seen` տողը ցույց է տալիս հասանելի բուքմեյքերների key-երը։ Variables-ում ավելացրու `BOOKMAKERS` (օր.՝ `onexbet,marathonbet`)՝ ահազանգեր միայն դրանց համար։

## Վիլկաներ (Surebets)
Սկաները նաև փնտրում է վիլկաներ՝ լավագույն գործակիցները տարբեր բուքմեյքերներից, որտեղ `Σ(1/odds) < 1`։ Կանխադրված՝ օգտագործվում են `BOOKMAKERS`-ի բուքմեյքերները. ավելի շատ վիլկա գտնելու համար ավելացրու `ARB_BOOKMAKERS` (օր.՝ `onexbet,marathonbet,betfair_ex_eu`)։ Պարամետրեր՝ `ARB_TOTAL=100`, `ARB_MIN_PROFIT=0.005`, `ARB_MAX_PROFIT=0.10`։

## Կոճակներ բոտում
Բոտին գրիր ցանկացած հաղորդագրություն (օր.՝ `/start`) → կհայտնվի մենյու՝ 🌐 All / 🔴 Live only / 📅 Pre-match only։ Ընտրությունը կիրառվում է հաջորդ սկանից (≤15 րոպե)։ Live mode-ում վիլկաները անջատված են։\n
## Ձեռքով գործարկում
Ավտոմատ ժամանակացույցը անջատված է (credit-ների խնայողություն)։ Սկանը գործարկվում է **Actions → Value Bet Scanner → Run workflow**։ Ավտոմատ 15 րոպեն մեկ վերադարձնելու համար `scanner.yml`-ում հանիր `schedule` տողերի `#`-ը։
