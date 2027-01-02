// Renders vertical Pinterest pins (1000x1500 JPEG) and a bulk-upload CSV.
// Usage: node pins.js            (reads ../products.json, writes ../pins/)
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');

const ROOT = path.resolve(__dirname, '..');
const OUT = path.join(ROOT, 'pins');
const data = JSON.parse(fs.readFileSync(path.join(ROOT, 'products.json'), 'utf8'));
const SITE = data.site_url.replace(/\/$/, '');
// Pins are served from the public GitHub repo; Pinterest copies each image when the pin is created.
const IMG_BASE = 'https://raw.githubusercontent.com/gugodavtyan555/gugodavtyan555/claude/online-shop-sales-scheme-typp8c/shop/pins/';
fs.mkdirSync(OUT, { recursive: true });

// Which product image and board a blog guide's pin uses.
const BLOG_PRODUCT = {
  'debt-snowball-vs-avalanche': 'debt-payoff-planner', '50-30-20-budget-rule': 'budget-planner',
  'track-small-business-income-expenses': 'small-business-tracker', 'how-much-to-save-each-month-for-a-goal': 'savings-goals-tracker',
  'how-to-pay-off-credit-card-debt-fast': 'debt-payoff-planner', 'sinking-funds-explained': 'savings-goals-tracker',
  'how-to-make-a-budget-in-google-sheets': 'budget-planner', 'how-to-set-financial-goals-for-2027': '2027-planner',
  'christmas-party-games-for-adults': 'holiday-party-mega-bundle', 'christmas-trivia-questions-and-answers': 'free-christmas-games',
  'thanksgiving-games-for-family': 'thanksgiving-party-games', 'new-years-eve-party-ideas-at-home': 'new-years-eve-party-games',
  'how-to-host-a-murder-mystery-party': 'murder-mystery-mistletoe-manor',
  'new-year-budget-reset': 'budget-planner', 'small-business-tax-prep-checklist': 'small-business-tracker',
};

const BOARDS = {
  'vision-board-kit-2027': 'Vision Board 2027',
  'glow-up-challenge-2027': 'Vision Board 2027',
  'reading-journal': 'Reading Journal Ideas',
  'coquette-wall-art': 'Coquette Aesthetic',
  'word-search-large-print': 'Puzzle Books',
  'sudoku-puzzle-book': 'Puzzle Books',
  'mazes-for-kids': 'Puzzle Books',
  'puzzle-bundle': 'Puzzle Books',
  'christmas-party-games': 'Christmas Party Ideas',
  'thanksgiving-party-games': 'Puzzle Books',
  'murder-mystery-mistletoe-manor': 'Christmas Party Ideas',
  'new-years-eve-party-games': 'Christmas Party Ideas',
  'escape-room-clockwork-lab': 'Puzzle Books',
  'resume-templates': 'Resume Templates',
  'boho-wall-art': 'Wall Art Prints',
  'armenian-alphabet-kids': 'Armenian for Kids',
  'wedding-planner-bundle': 'Wedding Planning',
  'free-puzzle-sampler': 'Puzzle Books',
  'free-christmas-games': 'Christmas Party Ideas',
  'free-wedding-checklist': 'Wedding Planning',
  'holiday-budget-planner': 'Budget Templates',
  'free-budget-template': 'Budget Templates',
  'budget-planner': 'Budget Templates',
  'debt-payoff-planner': 'Debt Payoff Plan',
  'small-business-tracker': 'Small Business Finance',
  'savings-goals-tracker': 'Saving Money Tips',
  '2027-planner': '2027 Planner',
  'money-bundle': 'Budget Templates',
  'holiday-party-mega-bundle': 'Christmas Party Ideas',
  'valentines-day-party-games': 'Valentine Party Ideas',
  'big-game-football-party-games': 'Game Day Party',
  'mandala-coloring-pages': 'Coloring Pages',
  'kids-chore-reward-charts': 'Kids Chore Charts',
  'meal-planner-grocery-list': 'Saving Money Tips',
  'habit-tracker-2027': '2027 Planner',
  'nursery-wall-art': 'Wall Art Prints',
  'christmas-coloring-pages': 'Coloring Pages',
  'baby-shower-games': 'Baby Shower Ideas',
  'kids-birthday-party-games': 'Kids Birthday Party',
  'preschool-kindergarten-worksheets': 'Preschool Activities',
  'budget-reset-ebook': 'Budget Templates',
  'debt-free-ebook': 'Debt Payoff Plan',
};

// [product or article id, headline, small line above, description, keywords]
const PINS = [
  ['budget-planner', 'Monthly Budget Spreadsheet That Does the Math for You', 'Excel + Google Sheets', 'Set a budget for every category, log your spending, and watch budget vs. actual update by itself. Includes a dashboard, savings rate and a 12-month summary.', 'budget spreadsheet, monthly budget template, budget planner, google sheets budget'],
  ['budget-planner', 'Stop Wondering Where Your Money Went', 'Budget planner template', 'A simple monthly budget template: type in your transactions and see exactly where every dollar goes, with an over-budget warning for each category.', 'budgeting for beginners, money tracker, expense tracker, budget template'],
  ['budget-planner', 'Budget vs. Actual Tracker', 'Monthly budget dashboard', 'Compare what you planned with what you spent, category by category. Works in Excel, Google Sheets, LibreOffice and Numbers.', 'budget tracker, budget vs actual, household budget, personal finance'],
  ['budget-planner', 'Easy Budget Template for Beginners', 'No formulas to write', 'Ready-made budget spreadsheet with dropdowns, a dashboard and an annual summary. Fill in the yellow cells; everything else is calculated.', 'easy budget, budget for beginners, budget spreadsheet template, money management'],
  ['debt-payoff-planner', 'See Your Exact Debt-Free Date', 'Debt payoff planner', 'Enter your debts, pick Snowball or Avalanche, and see the month you become debt-free, total interest and the payoff month of every debt.', 'debt free, debt payoff plan, debt snowball, debt avalanche'],
  ['debt-payoff-planner', 'Debt Snowball vs. Avalanche Calculator', 'Compare both methods', 'Switch between the snowball and avalanche methods with one click and compare total interest. Freed-up minimum payments roll over automatically.', 'debt snowball calculator, debt avalanche, pay off debt, debt tracker'],
  ['debt-payoff-planner', 'Debt Payoff Tracker Spreadsheet', 'Up to 10 debts', 'Credit cards, car loan, student loans: track up to 10 debts and see a month-by-month payoff schedule. Excel and Google Sheets.', 'debt payoff tracker, debt spreadsheet, credit card debt, student loan payoff'],
  ['debt-payoff-planner', 'Make a Debt-Free Plan in 10 Minutes', 'Snowball or avalanche', 'Type in balances, interest rates and minimum payments. The planner builds your debt-free plan and shows how much an extra payment saves.', 'debt free journey, get out of debt, debt plan, money goals'],
  ['small-business-tracker', 'Small Business Bookkeeping Spreadsheet', 'Income + expenses + P&L', 'Log every sale and expense, get a monthly profit & loss statement and an estimate of what to set aside for taxes. Excel and Google Sheets.', 'small business bookkeeping, bookkeeping spreadsheet, profit and loss template, small business tips'],
  ['small-business-tracker', 'Income & Expense Tracker for Etsy Sellers', 'For freelancers and shops', 'A simple ledger and dashboard for Etsy and Shopify sellers, freelancers and side hustles. See your profit and margin month by month.', 'etsy seller tips, income and expense tracker, side hustle, freelancer finances'],
  ['small-business-tracker', 'Simple Profit & Loss Template', 'Monthly P&L by category', 'Your monthly profit and loss statement, built automatically from your transactions. Handy at tax time.', 'profit and loss statement, P&L template, business finances, small business accounting'],
  ['small-business-tracker', 'Know How Much to Save for Taxes', 'Tax set-aside calculator', 'Set your own rate and the tracker shows how much of your profit to put aside for taxes each month. Plus a full income and expense ledger.', 'self employed taxes, tax savings, small business taxes, freelancer taxes'],
  ['savings-goals-tracker', 'Savings Goals Tracker with Progress Bars', 'Up to 12 goals', 'Set goals with a target and a deadline, log deposits and watch the progress bars fill up. Shows how much to save each month.', 'savings tracker, savings goals, savings challenge, money saving'],
  ['savings-goals-tracker', 'Sinking Funds Tracker Spreadsheet', 'Plan for big expenses', 'Track sinking funds for holidays, car repairs and insurance. Each goal shows saved, remaining and the monthly amount you need.', 'sinking funds, sinking funds tracker, budget savings, money planning'],
  ['savings-goals-tracker', 'How Much to Save Each Month for Every Goal', 'Automatic monthly amount', 'The tracker divides what is left by the months to your deadline, so you always know your monthly savings target.', 'how to save money, savings plan, saving goals, financial goals'],
  ['savings-goals-tracker', 'Emergency Fund Tracker', 'Build your safety net', 'Track your emergency fund and other goals in one place. Progress bars, deadlines and the amount to save each month.', 'emergency fund, emergency savings, save money, financial freedom'],
  ['2027-planner', '2027 Digital Planner for GoodNotes', 'Hyperlinked · 85 pages', 'Tap the tabs to jump from year to month to week. Monthly calendars, weekly pages, habit trackers and notes. Works in any PDF app.', '2027 digital planner, goodnotes planner, ipad planner, digital planner'],
  ['2027-planner', '2027 Printable Planner: Letter & A4', 'Print at home', 'Year at a glance, 12 monthly calendars, 53 weekly pages and habit trackers. Prints on US Letter or A4 paper.', '2027 planner printable, printable planner, weekly planner, monthly planner'],
  ['2027-planner', 'Hyperlinked iPad Planner 2027', 'Year · month · week · habits', 'A clean, minimal hyperlinked planner for iPad. Use it in GoodNotes, Notability or Noteshelf.', 'hyperlinked planner, ipad planner 2027, notability planner, minimalist planner'],
  ['2027-planner', 'Plan Your 2027 Week by Week', 'Weekly + monthly pages', 'Weekly pages with a to-do list, monthly goals and priorities, and a habit tracker for every month.', 'weekly planner, 2027 goals, planner ideas, plan with me'],
  ['money-bundle', '5 Money Templates in 1 Bundle', 'Save $15', 'Budget planner, debt payoff planner, savings tracker, small business tracker and a 2027 planner in one download.', 'personal finance bundle, budget bundle, finance templates, money organization'],
  ['money-bundle', 'Get Your Money Organized for 2027', 'The complete money bundle', 'Everything you need for a calm money year: budget, debt, savings and business spreadsheets plus a 2027 planner.', 'money organization, new year goals, financial planning, budget 2027'],
  ['money-bundle', 'Personal Finance Spreadsheet Bundle', 'Excel + Google Sheets + PDF', 'Four spreadsheets that do the math for you and a hyperlinked 2027 planner. Instant download, no subscription.', 'finance spreadsheet, personal finance, budget spreadsheet, excel templates'],
  ['money-bundle', 'Budget + Debt + Savings in One Download', 'All 5 templates', 'One bundle for your whole money plan. Pay once, keep the files forever.', 'budget planner bundle, debt free, savings plan, money tips'],
  ['blog:debt-snowball-vs-avalanche', 'Debt Snowball vs. Avalanche: Which Is Faster?', 'Worked example', 'A side-by-side example with five debts shows how much the avalanche method saves and why the snowball still works.', 'debt snowball, debt avalanche, pay off debt fast, debt free tips'],
  ['blog:50-30-20-budget-rule', 'The 50/30/20 Budget Rule, Explained', 'Step-by-step guide', 'Split your take-home pay into needs, wants and savings, then turn it into a monthly budget you can actually follow.', '50/30/20 budget, budgeting tips, how to budget, budget for beginners'],
  ['blog:track-small-business-income-expenses', 'How to Track Small Business Expenses', 'A 15-minute weekly routine', 'Categories, a ledger, a monthly profit & loss and a tax set-aside: simple bookkeeping for freelancers and online sellers.', 'small business tips, bookkeeping for beginners, track expenses, small business finances'],
  ['blog:how-much-to-save-each-month-for-a-goal', 'How Much Should You Save Each Month?', 'One simple formula', 'Use one formula to know exactly how much to save each month for an emergency fund, a vacation or a house deposit.', 'how much to save, savings tips, saving money, money goals'],
];

// Batch 2 (Nov 2026): holiday planner, free template and the new guides. Seasonal ones first.
const PINS2 = [
  ['holiday-budget-planner', 'Christmas Budget Planner Spreadsheet', 'Holiday 2026', 'Plan every gift and holiday cost against one total budget. Tick bought and wrapped, and see what is left to spend.', 'christmas budget, holiday budget planner, christmas planning, gift budget'],
  ['free-budget-template', 'Free One-Page Budget Template', 'Free download', 'A free one-page budget that splits your pay into needs, wants and savings and compares it with the 50/30/20 rule.', 'free budget template, free printable budget, 50 30 20 budget, budget spreadsheet free'],
  ['holiday-budget-planner', 'Holiday Gift List + Budget Tracker', 'Never overspend at Christmas', 'One list for everyone you buy for: gift ideas, budget, actual cost, bought and wrapped. Excel and Google Sheets.', 'christmas gift list, gift tracker, holiday gift ideas, christmas organization'],
  ['blog:how-to-make-a-budget-in-google-sheets', 'How to Make a Budget in Google Sheets', 'Step by step, with formulas', 'Build a simple monthly budget in Google Sheets with SUMIFS, dropdowns and a budget vs. actual chart.', 'google sheets budget, budget spreadsheet, how to budget, google sheets tips'],
  ['blog:how-to-set-financial-goals-for-2027', 'How to Set Financial Goals for 2027', 'New year money plan', 'Review 2026, pick three money goals, turn them into monthly numbers and check in every week.', 'financial goals, new year goals 2027, money goals, new year resolutions'],
  ['free-budget-template', 'Is Your Budget 50/30/20? Free Checker', 'Free spreadsheet', 'Type in your take-home pay and costs and see how your split compares with 50% needs, 30% wants, 20% savings.', '50/30/20 rule, budget for beginners, free budget spreadsheet, money tips'],
  ['blog:how-to-pay-off-credit-card-debt-fast', 'How to Pay Off Credit Card Debt Fast', '6 steps that work', 'See how much a bigger monthly payment saves on a $5,000 card balance, plus six steps to clear credit card debt faster.', 'pay off credit card debt, debt free tips, credit card debt, debt payoff'],
  ['holiday-budget-planner', 'Plan a Stress-Free Christmas on a Budget', 'Gifts · food · decor · travel', 'Holiday budget dashboard: plan vs. total budget, spent so far and left to spend, by gift group.', 'christmas on a budget, frugal christmas, holiday spending, budget christmas'],
  ['blog:sinking-funds-explained', 'Sinking Funds Explained', 'Stop big bills wrecking your budget', 'What sinking funds are, the most common ones and how much to put in each month.', 'sinking funds, sinking funds list, budgeting tips, saving money tips'],
  ['free-budget-template', 'Free Budget Spreadsheet for Beginners', 'Excel + Google Sheets', 'Start budgeting today with a free one-page template. Download and fill in the yellow cells.', 'budget for beginners, free budget spreadsheet, budgeting 101, simple budget'],
];

// Batch 3 (Nov 7, 2026): puzzle books. Mazes and the bundle come last because they go live on Gumroad later the same day.
const PINS3 = [
  ['word-search-large-print', 'Large Print Word Search Puzzles', 'Printable · answers included', '50 relaxing word searches with big, easy-to-read letters. Words never run backwards. Print on Letter or A4.', 'large print word search, printable word search, word search for seniors, word find'],
  ['sudoku-puzzle-book', '120 Printable Sudoku Puzzles', 'Easy to expert', 'Four levels, two puzzles per page, and every puzzle has exactly one solution. Answers at the back.', 'printable sudoku, sudoku puzzles, brain games, sudoku for beginners'],
  ['word-search-large-print', 'Word Search for Seniors: Big Letters', 'Easy on the eyes', 'Themed puzzles with large 15 x 15 grids and a tick-box word list. A calm, screen-free activity.', 'word search for seniors, activities for seniors, large print puzzles, brain exercise'],
  ['sudoku-puzzle-book', 'Sudoku for Beginners to Experts', 'Printable puzzle book', 'Start easy and work up to expert. Every grid is computer-checked so you never need to guess.', 'sudoku book, logic puzzles, puzzle book, printable games'],
  ['word-search-large-print', 'Christmas & Winter Word Search', 'Printable holiday puzzles', 'Holiday, winter and New Year word searches with big letters, plus 47 more themes. Great for family gatherings.', 'christmas word search, holiday printables, winter activities, christmas activities'],
  ['sudoku-puzzle-book', 'Screen-Free Brain Games: Sudoku', 'Print at home', 'Keep your mind sharp with 120 sudoku puzzles you can print as often as you like.', 'brain games, screen free activities, sudoku printable, puzzle lovers'],
  ['mazes-for-kids', 'Printable Mazes for Kids', 'Ages 5–10 · 60 mazes', '60 mazes that grow from simple to tricky, with every solution drawn at the back. Great for road trips and rainy days.', 'mazes for kids, printable mazes, kids activities, rainy day activities'],
  ['puzzle-bundle', 'Printable Puzzle Book Bundle', 'Word search · sudoku · mazes', 'Three printable puzzle books in one download: 230 puzzles with answers, Letter and A4.', 'puzzle book bundle, printable puzzles, activity book, family activities'],
  ['mazes-for-kids', 'Screen-Free Activity: Maze Book', 'Easy · medium · hard', 'One maze per page with a clear start and finish. Every maze has exactly one path.', 'screen free kids activities, maze puzzles, kids printables, homeschool activities'],
  ['puzzle-bundle', '230 Printable Puzzles With Answers', 'For kids and grown-ups', 'Large print word search, sudoku and mazes for kids in one bundle. Print as many copies as you like.', 'printable activities, puzzle printables, brain teasers, family game night'],
];

// Batch 4 (Nov 8, 2026): Christmas Party Games. Seasonal, so these go to the front of the queue.
const PINS4 = [
  ['christmas-party-games', 'Christmas Party Games for the Whole Family', '9 printable games', 'Scavenger hunt, trivia, 30 bingo cards, charades, Who Am I? and more. Print at home and play tonight.', 'christmas party games, family christmas games, christmas activities, holiday party ideas'],
  ['christmas-party-games', 'Christmas Scavenger Hunt with Rhyming Clues', 'Kids love it', '12 rhyming clues that lead around the house to a hidden prize, with a hiding chart for grown-ups.', 'christmas scavenger hunt, scavenger hunt for kids, christmas morning ideas, kids christmas activities'],
  ['christmas-party-games', 'Printable Christmas Bingo: 30 Cards', 'Plus a caller sheet', '30 different bingo cards with festive words and a FREE square. Great for classrooms and family parties.', 'christmas bingo, printable bingo, classroom christmas party, christmas games for kids'],
  ['christmas-party-games', 'Christmas Trivia: 40 Questions + Answers', 'For kids and grown-ups', 'From the Twelve Days of Christmas to Christmas in Japan: 40 fun questions with an answer key.', 'christmas trivia, christmas quiz, holiday trivia, christmas party ideas'],
  ['christmas-party-games', 'Left-Right Christmas Gift Exchange Game', 'Original story included', 'Pass the presents left and right as the story is read aloud. Whoever holds a gift at the end keeps it!', 'left right game, gift exchange game, white elephant ideas, christmas party games'],
  ['christmas-party-games', 'Christmas Games for Kids: Print & Play', 'Charades · Would You Rather', 'Screen-free fun for Christmas Eve: charades, Would You Rather, word scramble and Finish the Carol.', 'christmas games for kids, christmas eve activities, screen free christmas, kids printables'],
];

// Batch 5 (Nov 9, 2026): Thanksgiving Party Games (Thanksgiving is Nov 26), front of the queue.
const PINS5 = [
  ['thanksgiving-party-games', 'Thanksgiving Games for the Whole Family', '9 printable games', 'Trivia, 30 bingo cards, a scavenger hunt, charades and gratitude Table Talk cards. Print at home and play after dinner.', 'thanksgiving games, family thanksgiving activities, thanksgiving party ideas, printable games'],
  ['thanksgiving-party-games', 'Thanksgiving Table Talk: 40 Gratitude Questions', 'Dinner conversation cards', 'Questions that get everyone sharing what they are thankful for, from kids to grandparents.', 'thanksgiving conversation starters, gratitude questions, thanksgiving table ideas, family dinner'],
  ['thanksgiving-party-games', 'Printable Thanksgiving Bingo: 30 Cards', 'Plus a caller sheet', '30 different bingo cards with turkey, pie and harvest words. Great for classrooms and family gatherings.', 'thanksgiving bingo, printable bingo, thanksgiving classroom party, kids thanksgiving activities'],
  ['thanksgiving-party-games', 'Thanksgiving Trivia: 40 Questions + Answers', 'From 1621 to pumpkin pie', 'The Mayflower, the Wampanoag, the first parade and turkey facts: 40 questions with an answer key.', 'thanksgiving trivia, thanksgiving quiz, thanksgiving facts, family game night'],
  ['thanksgiving-party-games', 'Pass the Pie: Thanksgiving Left-Right Game', 'Original story included', 'Pass the pie left and right while the story is read aloud. Whoever holds it at the end keeps it!', 'left right game, thanksgiving party games, thanksgiving activities for adults, pass the parcel'],
  ['thanksgiving-party-games', 'Thanksgiving Scavenger Hunt for Kids', '12 rhyming clues', 'Keep the kids busy while dinner cooks: rhyming clues lead around the house to a hidden prize.', 'thanksgiving scavenger hunt, kids thanksgiving games, thanksgiving activities for kids, scavenger hunt clues'],
];

// Batch 6 (Nov 9, 2026): the Christmas murder mystery party kit.
const PINS6 = [
  ['murder-mystery-mistletoe-manor', 'Host a Christmas Murder Mystery Party', '6–8 players · printable kit', 'Murder at Mistletoe Manor: 8 suspects, 20 evidence cards, invitations, a host script and a solution that really adds up.', 'murder mystery party, christmas murder mystery, christmas party ideas for adults, dinner party games'],
  ['murder-mystery-mistletoe-manor', 'Murder Mystery Dinner Party Game for 8', 'Christmas Eve, a snowed-in manor', 'Who poisoned Sir Nicholas\'s cocoa? Character booklets, clues, name tags and awards: just print and play.', 'murder mystery dinner, printable party game, christmas dinner party, game night ideas'],
  ['murder-mystery-mistletoe-manor', 'Christmas Party Idea: A Murder Mystery Night', 'Costumes · clues · suspects', 'Give every guest a secret, a motive and an alibi. Three rounds of clues lead to one killer.', 'christmas party theme, adult christmas party ideas, murder mystery night, holiday party games'],
  ['murder-mystery-mistletoe-manor', 'Printable Murder Mystery Party Kit', 'Invitations to solution', 'Everything you need to host: host guide, invitations, 8 character booklets, evidence cards, ballots and awards.', 'murder mystery kit, host a murder mystery, printable party kit, party planning'],
];

// Batch 7 (Nov 9, 2026): New Year's Eve games. Placed from queue position 28 (about Nov 21) so they go out
// 3-5 weeks before New Year's Eve, when people plan their parties.
const PINS7 = [
  ['new-years-eve-party-games', "New Year's Eve Games for Families", '9 printable games', 'Trivia on New Year traditions around the world, 30 bingo cards, a countdown hunt and Year in Review cards.', "new years eve games, family new years eve, new years eve with kids, nye party ideas"],
  ['new-years-eve-party-games', "New Year's Eve Trivia: Traditions Around the World", '40 questions + answers', '12 grapes in Spain, plates in Denmark, polka dots in the Philippines: how well do you know New Year?', "new years eve trivia, new year traditions, new years eve party games, trivia night"],
  ['new-years-eve-party-games', 'Year in Review + 2027 Wishes Cards', 'Look back · dream ahead', '40 conversation cards for New Year\'s Eve: the best moments of the year and big dreams for 2027.', "new years eve activities, year in review, 2027 goals, new years conversation starters"],
  ['new-years-eve-party-games', "Printable New Year's Eve Bingo", '30 cards + caller sheet', 'Confetti, countdown, sparklers and more: 30 different bingo cards to play before midnight.', "new years eve bingo, printable bingo, nye games for kids, new years party printables"],
];

// Batch 8 (Nov 9, 2026): escape room for kids. Evergreen, so spread out from queue position 16.
const PINS8 = [
  ['escape-room-clockwork-lab', 'Printable Escape Room for Kids', 'Ages 7–12 · 45 minutes', 'Six puzzles, one secret code: ciphers, a maze, Morse code and more. Set up at home in 15 minutes.', 'escape room for kids, printable escape room, kids party games, indoor activities for kids'],
  ['escape-room-clockwork-lab', 'DIY Escape Room Party at Home', 'Birthday party idea', 'Hide the envelopes, start the timer and let the kids crack the code. Hint cards and certificates included.', 'kids birthday party ideas, escape room party, birthday games for kids, diy escape room'],
  ['escape-room-clockwork-lab', 'Rainy Day Activity: Escape the Clockwork Lab', 'Screen-free fun', 'A story, six brain-teasing puzzles and a prize at the end. Every puzzle has one clear answer.', 'rainy day activities, screen free activities for kids, brain games for kids, boredom busters'],
  ['escape-room-clockwork-lab', 'Escape Room Puzzles for Kids (Printable)', 'Cipher · maze · Morse code', 'Great for classrooms, homeschool and sleepovers: kids practise maths, logic and reading while racing the clock.', 'escape room classroom, homeschool activities, logic puzzles for kids, educational games'],
];

// Batch 9 (Nov 9, 2026): resume templates, boho wall art and the Armenian alphabet pack.
const PINS9 = [
  ['resume-templates', 'Resume Templates for Word & Google Docs', '5 designs + cover letters', 'Classic, Modern, Two-Column, Minimal and Executive: one-page resumes you can edit in minutes. Letter and A4.', 'resume template, google docs resume, word resume template, job search tips'],
  ['boho-wall-art', 'Boho Wall Art Set of 6', 'Printable · mid-century', 'Warm earth-tone prints for a gallery wall: sun and hills, rainbow arches, Bauhaus shapes and more. 5 sizes each.', 'boho wall art, mid century modern art, printable wall art, gallery wall ideas'],
  ['armenian-alphabet-kids', 'Armenian Alphabet for Kids: Printable Pack', 'Հայոց այբուբեն', 'All 39 letters with colouring, tracing, an example word, flashcards and a poster. Eastern Armenian.', 'armenian alphabet, learn armenian, armenian for kids, armenian worksheets'],
  ['resume-templates', 'One-Page Resume That Gets Interviews', 'Edit in 10 minutes', 'Professional resume and cover letter templates with an editing guide and tips for writing strong bullet points.', 'resume tips, one page resume, cover letter template, career advice'],
  ['boho-wall-art', 'Gallery Wall Ideas: Earthy Abstract Prints', 'Download · print · frame', 'Six prints that work together in any room. Re-composed for every frame ratio, from 4x6 to 24x36 and A5 to A1.', 'gallery wall, living room wall decor, abstract art print, earthy home decor'],
  ['armenian-alphabet-kids', 'Teach Your Child the Armenian Alphabet', 'Colour · trace · learn', 'One page a day: colour the letter, say the word, trace the letters. With flashcards and a certificate.', 'armenian language, armenian heritage, bilingual kids, alphabet tracing'],
  ['resume-templates', 'Two-Column Resume Template', 'Modern and easy to edit', 'A clean two-column layout with a sidebar for skills and contact details. Word and Google Docs, Letter and A4.', 'two column resume, modern resume template, creative resume, resume design'],
  ['boho-wall-art', 'Mid-Century Rainbow & Sun Prints', 'Printable wall art', 'Rainbow arches, a sunset over hills and golden waves: cheerful boho prints for a nursery, bedroom or office.', 'rainbow wall art, sun print, nursery wall art, boho bedroom decor'],
  ['armenian-alphabet-kids', 'Armenian Flashcards for Kids', '39 letter cards', 'Capital and small letters with an example word and meaning on every card. Print, cut and play.', 'armenian flashcards, armenian school, diaspora kids, language learning'],
  ['resume-templates', 'Executive Resume Template', 'Bold header, serif style', 'A confident resume design with a coloured header and matching cover letter. Edit in Word or Google Docs.', 'executive resume, professional resume template, cv template, job application'],
  ['boho-wall-art', 'Bauhaus & Boho Leaf Wall Prints', 'Instant download', 'Geometric Bauhaus shapes and a boho leaf in terracotta, mustard and sage. 300 dpi, sharp up to 24x36.', 'bauhaus print, boho leaf art, geometric wall art, terracotta decor'],
  ['armenian-alphabet-kids', 'Armenian Alphabet Poster + Tracing Pages', 'Ages 3–8', 'A colourful alphabet poster for the wall and tracing pages for every letter, from Ա to Ֆ.', 'armenian alphabet poster, armenian printables, kids learning, homeschool armenian'],
];

// Batch 10 (Nov 9, 2026): wedding planner + bridal shower games.
const PINS10 = [
  ['wedding-planner-bundle', 'Wedding Planner Spreadsheet (Excel + Google Sheets)', 'Budget · guests · checklist', 'Plan the whole wedding in one file: days to go, budget vs. actual, RSVPs, meal counts and a dated checklist.', 'wedding planner, wedding planning checklist, wedding spreadsheet, wedding organization'],
  ['wedding-planner-bundle', 'Wedding Budget Template with Suggested Split', 'Know where every dollar goes', 'Enter your total budget and see a suggested split for venue, catering, photos and more. Track what is paid and still due.', 'wedding budget, wedding budget breakdown, budget wedding ideas, wedding planning tips'],
  ['wedding-planner-bundle', 'Wedding Guest List & RSVP Tracker', 'Meals · tables · thank-yous', 'Track RSVPs, meal choices, table numbers, gifts and thank-you cards for up to 300 guests.', 'wedding guest list, rsvp tracker, wedding seating chart, wedding organization'],
  ['wedding-planner-bundle', 'Bridal Shower Games: 9 Printable Games', 'Know the Bride · Bingo · Trivia', 'How well do you know the bride, wedding trivia, gift bingo, purse hunt, advice cards and more. Print and play.', 'bridal shower games, bridal shower ideas, printable shower games, bachelorette games'],
  ['wedding-planner-bundle', 'Wedding Checklist: 12 Months to I Do', '33 steps, dated for you', 'Every task from booking the venue to the rehearsal dinner, with due dates counted back from your wedding day.', 'wedding checklist, wedding timeline, engaged now what, wedding to do list'],
  ['wedding-planner-bundle', 'Bridal Shower Advice Cards for the Bride', 'Keepsake idea', '40 sweet and funny prompts for guests to finish: a keepsake the bride can read on her first anniversary.', 'bridal shower advice cards, advice for the bride, bridal shower keepsake, shower activities'],
];

// Batch 11 (Nov 11, 2026): free lead-magnet downloads.
const PINS11 = [
  ['free-christmas-games', 'Free Printable Christmas Games for the Whole Family', 'Free download · with answers', 'Free Christmas trivia (40 questions), word scramble and finish the carol. Print at home and play tonight.', 'free christmas games printable, christmas trivia, family christmas activities, christmas party games'],
  ['free-puzzle-sampler', 'Free Printable Puzzles: Word Search, Sudoku & Mazes', 'Free download', 'Try large-print word searches, easy sudoku and mazes for kids for free. Answers included.', 'free printable puzzles, free word search printable, free sudoku printable, mazes for kids'],
  ['free-wedding-checklist', 'Free Printable Wedding Checklist: 12-Month Timeline', 'Free download', 'Every wedding planning task from 12 months out to the big day, with tick-boxes. Print it or use it on a tablet.', 'free wedding checklist printable, wedding planning checklist, wedding timeline, engaged now what'],
  ['free-christmas-games', 'Christmas Trivia Questions and Answers (Free Printable)', '40 questions · answer key', 'Easy and fun Christmas trivia for kids and adults, plus a word scramble and carol game. Free to download.', 'christmas trivia questions, christmas trivia for kids, christmas games for adults, christmas printables'],
  ['free-puzzle-sampler', 'Free Sudoku and Word Search Printables for Adults', 'Large print · free', 'Big, easy-to-read puzzles to print at home. A free sampler from our puzzle books.', 'large print word search, sudoku for beginners, puzzles for seniors, free printables'],
  ['free-wedding-checklist', 'Wedding Planning Checklist: What to Do and When', 'Free printable', 'Engaged? Start here: 33 tasks by month, from booking the venue to the rehearsal dinner.', 'wedding planning checklist, wedding to do list, wedding planning tips, wedding checklist printable'],
];

// Batch 12 (Nov 11, 2026): holiday mega bundle, seasonal guides and more Christmas / New Year pins.
const PINS12 = [
  ['holiday-party-mega-bundle', 'Holiday Party Mega Bundle: 4 in 1', 'Save $15', 'Christmas party games, a Christmas murder mystery, New Year\'s Eve games and a gift budget planner in one download.', 'christmas party games, holiday party ideas, christmas printables, new years eve games'],
  ['holiday-party-mega-bundle', 'Every Game You Need for Christmas and New Year', 'One download · $19', '18 printable party games, a murder mystery dinner party and a holiday budget spreadsheet. Print at home.', 'christmas games for family, new years eve party ideas, christmas party planning, holiday games'],
  ['holiday-party-mega-bundle', 'Host the Best Holiday Party on Your Street', 'Christmas · Murder mystery · NYE', 'Games for kids and adults from Christmas Eve to midnight on New Year\'s Eve. Letter and A4.', 'holiday party games, christmas party ideas for adults, family christmas activities, party printables'],
  ['holiday-party-mega-bundle', 'Christmas Party Planning Kit: Games + Budget', 'Plan it, play it', 'Plan gifts and costs in a spreadsheet, then print the games: trivia, bingo, charades, scavenger hunt and more.', 'christmas party planning, christmas budget, christmas games printable, holiday hosting'],
  ['blog:christmas-party-games-for-adults', '15 Christmas Party Games for Adults', 'Ideas that really work', 'Icebreakers, table games, gift swaps and a murder mystery night, with the best picks for office, family and friends.', 'christmas party games for adults, office christmas party games, christmas games for groups, party ideas'],
  ['blog:christmas-party-games-for-adults', 'Office Christmas Party Games Everyone Joins', 'Easy to run', 'Trivia in teams, bingo, Would You Rather and more: games that work with a drink in one hand.', 'office christmas party games, work christmas party ideas, christmas team games, holiday party games'],
  ['blog:christmas-trivia-questions-and-answers', '20 Christmas Trivia Questions with Answers', 'Kids and adults', 'Easy and fun Christmas trivia for family night or the office party, plus a free printable with 40 questions.', 'christmas trivia questions and answers, christmas quiz, christmas trivia for kids, family games'],
  ['blog:christmas-trivia-questions-and-answers', 'Christmas Quiz Night at Home: Questions + Tips', 'Free printable', 'How to run a fun Christmas trivia round, with 20 questions to start and a free 40-question printable.', 'christmas quiz, christmas trivia night, family quiz night, christmas activities'],
  ['blog:thanksgiving-games-for-family', '10 Thanksgiving Games for the Whole Family', 'Before and after dinner', 'Scavenger hunt, bingo, gratitude cards, trivia and a pie-passing game that kids and grandparents love.', 'thanksgiving games for family, thanksgiving activities for kids, thanksgiving party ideas, family games'],
  ['blog:thanksgiving-games-for-family', 'What to Do on Thanksgiving While the Turkey Cooks', 'Easy family games', 'Simple games that keep kids busy and get relatives talking. Print them the day before.', 'thanksgiving activities, thanksgiving games for kids, thanksgiving day ideas, family traditions'],
  ['blog:new-years-eve-party-ideas-at-home', "New Year's Eve Party Ideas at Home", 'Plan + games', 'An hour-by-hour plan to midnight with games for families and friends, plus a Year in Review activity.', 'new years eve party ideas, new years eve at home, nye party games, new years eve with kids'],
  ['blog:new-years-eve-party-ideas-at-home', "New Year's Eve with Kids: Countdown Plan", 'Fun at home', 'Celebrate early in another time zone, play a countdown scavenger hunt and make a wishes time capsule.', 'new years eve with kids, new years eve activities for kids, kids countdown, family new year'],
  ['blog:how-to-host-a-murder-mystery-party', 'How to Host a Murder Mystery Party', 'Step-by-step guide', 'Guests, invitations, costumes, the three rounds and the big reveal: everything a first-time host needs.', 'how to host a murder mystery party, murder mystery dinner party, murder mystery party ideas, party games for adults'],
  ['blog:how-to-host-a-murder-mystery-party', 'Murder Mystery Dinner Party: Hosting Tips', 'For first-time hosts', 'Plan 2–3 hours, serve dinner between rounds and give prizes for best detective and best liar.', 'murder mystery dinner, dinner party ideas, murder mystery game, adult party ideas'],
  ['christmas-party-games', 'Christmas Games for Family Night', '9 games · 64 pages', 'Trivia, bingo, charades, scavenger hunt and a Left-Right gift game. Print at home and play tonight.', 'christmas games for family, family christmas activities, christmas printables, christmas eve games'],
  ['christmas-party-games', 'Christmas Scavenger Hunt with Rhyming Clues', 'Kids love it', '12 rhyming clues and a hiding chart: hide them around the house and let the kids find the prize.', 'christmas scavenger hunt, christmas activities for kids, christmas morning ideas, treasure hunt'],
  ['christmas-party-games', 'Christmas Charades and Who Am I? Cards', '80 printable cards', 'Easy party games for kids and adults. Cut out the cards and play in teams.', 'christmas charades, christmas party games, who am i game, christmas games for groups'],
  ['christmas-party-games', 'Christmas Classroom Party Games', 'Teachers and parents', 'Word scramble, bingo and Finish the Carol: quiet and lively games for a class party.', 'christmas classroom party, christmas games for kids, christmas worksheets, school christmas party'],
  ['murder-mystery-mistletoe-manor', 'Christmas Murder Mystery for 6–8 Players', 'Murder at Mistletoe Manor', '8 suspects, 20 evidence cards, invitations and a host script. Everything you need, ready to print.', 'christmas murder mystery, murder mystery party kit, christmas dinner party, party games for adults'],
  ['murder-mystery-mistletoe-manor', 'A Christmas Dinner Party with a Twist', 'Who killed Sir Nicholas?', 'Turn Christmas dinner into a murder mystery. No acting needed: guests read from their booklets.', 'murder mystery dinner party, christmas party ideas for adults, dinner party games, christmas eve ideas'],
  ['murder-mystery-mistletoe-manor', 'Printable Murder Mystery Game for Adults', 'Play at home', 'Three rounds of secrets, alibis and evidence, then everyone votes on the killer.', 'murder mystery game, printable party game, adult game night, christmas party games'],
  ['murder-mystery-mistletoe-manor', 'Murder Mystery Party Costume and Food Ideas', 'Christmas manor theme', 'Each guest gets a character and costume idea. Serve dinner between rounds and dessert before the reveal.', 'murder mystery costumes, murder mystery party food, themed dinner party, christmas party theme'],
  ['new-years-eve-party-games', "New Year's Eve Games for the Whole Family", '9 printable games', 'Trivia, bingo, a countdown scavenger hunt and Year in Review cards. Count down to 2027 together.', 'new years eve games, new years eve party games, family new years eve, nye printables'],
  ['new-years-eve-party-games', 'Countdown to Midnight Scavenger Hunt', '12 clues · 12 hours', 'Hide a clue for every hour; the last one leads to the party poppers at midnight.', 'new years eve scavenger hunt, new years eve kids, countdown ideas, nye activities'],
  ['new-years-eve-party-games', "New Year's Eve Trivia: Traditions Around the World", '40 questions', 'Grapes in Spain, the ball drop and Hogmanay: 40 questions with answers for teams.', 'new years eve trivia, new year traditions, nye quiz, new years eve party ideas'],
  ['new-years-eve-party-games', 'Year in Review Cards for New Year\'s Eve', '40 prompts', 'Look back on 2026 and write wishes for 2027. Seal them in a jar to open next year.', 'year in review, new years eve activities, new year reflection, new years resolutions'],
  ['holiday-budget-planner', 'Christmas Budget Spreadsheet: Gifts + Costs', 'Excel + Google Sheets', 'Plan every gift and holiday cost against one total budget and see what is left to spend.', 'christmas budget, christmas gift list, holiday budget spreadsheet, frugal christmas'],
  ['holiday-budget-planner', "Don't Overspend This Christmas", 'Gift list + budget', 'Track bought and wrapped gifts, food, decorations and travel in one simple spreadsheet.', 'christmas on a budget, christmas money saving, holiday spending tracker, gift planner'],
  ['escape-room-clockwork-lab', 'Printable Escape Room for Kids: Holiday Break Idea', 'Ages 7–12', 'Six puzzles, hint cards and a certificate. A great rainy-day or holiday-break activity at home.', 'escape room for kids, printable escape room, winter break activities, kids party games'],
  ['escape-room-clockwork-lab', 'DIY Escape Room Birthday Party', 'Print and play', 'Set it up in 15 minutes: six puzzles that kids solve together in about 45 minutes.', 'escape room party, kids birthday party ideas, diy escape room, party games for kids'],
  ['thanksgiving-party-games', 'Thanksgiving Games for Kids and Adults', '9 printable games', 'Trivia, 30 bingo cards, scavenger hunt, gratitude table talk and Pass the Pie.', 'thanksgiving games, thanksgiving party games, thanksgiving printables, family games'],
  ['thanksgiving-party-games', 'Thanksgiving Table Talk Gratitude Cards', 'Start real conversations', 'Put a few cards at each place setting: questions that get the whole table talking.', 'thanksgiving gratitude, thanksgiving table ideas, thanksgiving conversation starters, thankful activities'],
  ['free-christmas-games', 'Free Christmas Word Scramble Printable', 'With answers', '25 festive words to unscramble, plus Christmas trivia and Finish the Carol. Free download.', 'christmas word scramble, free christmas printables, christmas worksheets for kids, christmas games'],
  ['free-christmas-games', 'Finish the Carol: Free Christmas Game', 'Free printable', 'Fill in the missing word from 16 traditional carols. A fun table game for all ages.', 'christmas carol game, christmas music games, free christmas games, family christmas games'],
];

// Batch 13 (Nov 11, 2026): Valentine's Day and Big Game football party games. Queued at the end so they
// start in mid-December, about 8 weeks before February.
const PINS13 = [
  ['valentines-day-party-games', "Valentine's Day Party Games for Kids", '9 printable games', 'Scavenger hunt, trivia, 30 bingo cards, charades and kindness cards. Print at home or for the class party.', "valentines day games for kids, valentines party ideas, valentines printables, kids party games"],
  ['big-game-football-party-games', 'Football Party Games for Game Day', 'Squares · bingo · trivia', 'A 100-square pool, prediction sheet, 30 bingo cards and more for your game day party. Print and play.', 'football party games, game day party ideas, football squares, football party printables'],
  ['valentines-day-party-games', 'Classroom Valentine Party Games', 'Teachers love these', 'Bingo for the whole class, a word scramble, trivia and kindness cards that kids give to classmates.', "classroom valentines party, valentines day activities for kids, school valentine party, valentines worksheets"],
  ['big-game-football-party-games', 'Printable Football Squares Grid', '100 squares · 4 winners', 'Write the teams, sell the squares, draw the numbers: a winner every quarter. Includes a prediction sheet.', 'football squares, football pool grid, game day party games, football party ideas'],
  ['valentines-day-party-games', "Valentine's Day Bingo: 30 Printable Cards", 'Plus caller sheet', 'Every card is different, so there is one winner at a time. Easy for kids, families and classrooms.', "valentines bingo, valentines day games, valentine party games, printable bingo"],
  ['big-game-football-party-games', 'Game Day Bingo: Plays, Ads and Snacks', '30 different cards', 'Mark off touchdowns, funny ads, fumbles and halftime moments. Fun for fans and non-fans alike.', 'football bingo, game day bingo, commercial bingo, football party games'],
  ['valentines-day-party-games', "Valentine's Day Scavenger Hunt with Rhyming Clues", 'Love note hunt', '12 sweet rhyming clues that lead to a prize. A fun Valentine morning surprise for kids.', "valentines scavenger hunt, valentines day ideas for kids, valentine morning, treasure hunt clues"],
  ['big-game-football-party-games', 'Big Game Prediction Sheet', 'Before kickoff', 'Coin toss, first score, halftime leader and more: 18 predictions and a tie-breaker. Most points wins.', 'football predictions, game day party ideas, football party games, prop bets printable'],
  ['valentines-day-party-games', "Kindness Cards for Valentine's Day", '40 compliment prompts', 'Finish a kind sentence for someone in the room. Perfect for classrooms and families.', "kindness activities, valentines day for kids, compliment cards, social emotional learning"],
  ['big-game-football-party-games', 'Football Trivia Questions with Answers', '40 questions', 'Rules, scoring and big game facts: play in teams at halftime. Answer key included.', 'football trivia, football quiz, game day games, football party ideas'],
  ['valentines-day-party-games', "Valentine's Day Trivia for Kids and Adults", '40 questions + answers', 'Cupid, chocolates, love around the world and fairy tales: a fun quiz for family or class.', "valentines day trivia, valentines quiz, valentines day facts, valentine games"],
  ['big-game-football-party-games', 'How to Host a Game Day Party', 'Checklist + games', 'A week-by-week party checklist plus squares, predictions, bingo and charades for halftime.', 'game day party, football party ideas, big game party, party checklist'],
];

// Batch 14 (Nov 22, 2026): New Year money reset, 2027 goals, debt-free year and tax prep for late Dec / January.
const PINS14 = [
  ['blog:new-year-budget-reset', 'New Year Budget Reset in 7 Steps', 'Start 2027 organized', 'Total up December, rebuild your categories, set three goals and automate them. One evening, whole year sorted.', 'new year budget, budget reset, january budget, money goals 2027'],
  ['blog:new-year-budget-reset', 'January Money Checklist', 'Fresh start', 'Cancel forgotten subscriptions, set your 2027 goals and plan a monthly 15-minute money check-in.', 'january money checklist, new year finance, budgeting tips, save money 2027'],
  ['blog:new-year-budget-reset', 'How to Recover From Holiday Spending', 'After Christmas', 'A calm plan to get back on track in January without guilt: total, reset, automate.', 'holiday spending, after christmas budget, money reset, budgeting for beginners'],
  ['blog:small-business-tax-prep-checklist', 'Small Business Tax Prep Checklist', 'Before tax season', 'Income, expenses by category, receipts, mileage and home office: what to gather for your accountant.', 'small business taxes, tax prep checklist, freelancer taxes, bookkeeping tips'],
  ['blog:small-business-tax-prep-checklist', 'Freelancer Taxes: Get Organized in December', 'Year-end checklist', 'Group your expenses, match receipts and check your tax set-aside before January.', 'freelancer taxes, self employed tips, year end bookkeeping, small business finance'],
  ['small-business-tracker', 'Income & Expense Tracker for Tax Time', 'Excel + Google Sheets', 'Every transaction by category with monthly totals, profit and a dashboard. Ready for your accountant.', 'income expense tracker, small business bookkeeping, tax prep spreadsheet, side hustle'],
  ['small-business-tracker', 'Start 2027 With Clean Business Books', 'Simple bookkeeping', 'Ten minutes a week: log income and expenses and see profit by month. Made for freelancers and makers.', 'bookkeeping spreadsheet, small business finance, freelancer tools, business budget'],
  ['budget-planner', 'Monthly Budget Spreadsheet for 2027', 'Excel + Google Sheets', 'Budget vs. actual by category, what is left and your savings rate, calculated for you every month.', 'monthly budget spreadsheet, budget template 2027, google sheets budget, personal finance'],
  ['budget-planner', 'The Budget That Actually Works in January', 'Real numbers', 'Built from what you really spend, with automatic totals and a simple dashboard.', 'budget planner, how to budget, budgeting tips, money management'],
  ['debt-payoff-planner', 'Make 2027 Your Debt-Free Year', 'Snowball or avalanche', 'See your debt-free date and total interest for both methods. Add extra payments and watch the date move.', 'debt free 2027, debt payoff planner, debt snowball, pay off debt'],
  ['debt-payoff-planner', 'Pay Off Holiday Credit Card Debt Fast', 'Payoff plan', 'List your cards, add an extra amount each month and get a month-by-month plan to zero.', 'credit card debt, pay off debt fast, holiday debt, debt payoff spreadsheet'],
  ['savings-goals-tracker', '2027 Savings Goals Tracker', 'Emergency fund · trip · car', 'Set goals with dates, see how much to save each month and track progress with bars.', 'savings goals, savings tracker, emergency fund, savings challenge 2027'],
  ['savings-goals-tracker', 'Start an Emergency Fund in January', 'Month by month', 'Pick a target and a date; the tracker tells you how much to save each payday.', 'emergency fund, how to save money, savings plan, money goals'],
  ['2027-planner', '2027 Digital Planner with Goals Pages', 'iPad · Letter · A4', 'Year, month and week pages with habit trackers and goal planning, all hyperlinked.', '2027 planner, digital planner, goal planner, goodnotes planner'],
  ['2027-planner', 'Set Your 2027 Goals: Planner Pages', 'Plan the year', 'Yearly goals, monthly priorities and weekly check-ins in one printable or digital planner.', 'goal setting 2027, new year goals, planner printable, productivity planner'],
  ['money-bundle', 'New Year Money Bundle: 5 Tools', 'Save $15', 'Budget, debt payoff, savings goals, business tracker and the 2027 planner in one download.', 'personal finance bundle, budget templates, new year money goals, finance spreadsheets'],
  ['money-bundle', 'Everything to Organize Your Money in 2027', 'One download', 'Five spreadsheets and a planner that work together for budget, debt and savings.', 'money organization, finance planner, budget bundle, financial goals'],
  ['free-budget-template', 'Free Budget Template for the New Year', 'Free download', 'A one-page 50/30/20 budget that shows if your spending is on track. Excel and Google Sheets.', 'free budget template, 50 30 20 budget, free budget spreadsheet, new year budget'],
  ['blog:how-to-set-financial-goals-for-2027', 'How to Set Money Goals You Actually Keep', '2027 edition', 'Three goals, a number and a date, monthly amounts and weekly actions: the simple routine.', 'financial goals 2027, new year resolutions money, goal setting, personal finance tips'],
  ['blog:debt-snowball-vs-avalanche', 'Debt Snowball or Avalanche for 2027?', 'Worked example', 'Five debts, $250 extra a month: see which method pays off faster and costs less.', 'debt snowball vs avalanche, pay off debt, debt free journey, debt payoff'],
  ['blog:sinking-funds-explained', 'Sinking Funds: Never Be Surprised by a Bill', 'Plan ahead', 'Save a little every month for holidays, car repairs and insurance so big bills stop hurting.', 'sinking funds, budgeting tips, save money, money saving ideas'],
  ['blog:50-30-20-budget-rule', 'The 50/30/20 Rule for Your 2027 Budget', 'Simple budgeting', 'Needs, wants and savings: how to split your take-home pay, with a free checker.', '50 30 20 budget, budgeting for beginners, budget rule, personal finance'],
];

// Batch 15 (Nov 28, 2026): mandala coloring pages and kids chore / reward charts.
const PINS15 = [
  ['mandala-coloring-pages', 'Mandala Coloring Pages for Adults', '40 printable designs', 'Relaxing mandalas from easy to detailed, plus winter snowflake designs. Print at home and unwind.', 'mandala coloring pages, adult coloring pages, printable coloring, relaxing activities'],
  ['kids-chore-reward-charts', 'Chore Charts for Kids Ages 3–12', 'Ready to print', 'Weekly chore charts by age, routine checklists, sticker charts and reward coupons.', 'chore chart for kids, kids chores by age, printable chore chart, parenting tips'],
  ['mandala-coloring-pages', 'Winter Snowflake Mandalas to Color', 'Cozy winter activity', '10 snowflake mandalas plus 30 more designs. Perfect for snowy evenings and handmade cards.', 'winter coloring pages, snowflake coloring, christmas coloring pages, mandala'],
  ['kids-chore-reward-charts', 'Morning and Bedtime Routine Charts', 'No more nagging', 'Simple step-by-step checklists that help kids get ready on their own.', 'morning routine chart, bedtime routine for kids, kids routine printable, toddler routine'],
  ['mandala-coloring-pages', 'Easy Mandalas for Kids and Beginners', 'Bold lines', 'Big spaces and thick lines that are easy to color with crayons and markers.', 'easy mandala, coloring pages for kids, beginner coloring, kids activities'],
  ['kids-chore-reward-charts', 'Printable Reward Chart: 10, 20 and 30 Stars', 'Sticker charts', 'Color in a star for every good job and choose a reward together. Plus 12 reward coupons.', 'reward chart printable, sticker chart, behavior chart for kids, positive parenting'],
  ['mandala-coloring-pages', 'Coloring for Stress Relief', 'Mindful printable', 'Slow down with detailed mandalas for fine-tip pens and colored pencils.', 'stress relief coloring, mindfulness activities, self care ideas, adult coloring'],
  ['kids-chore-reward-charts', 'Age-Appropriate Chores for Kids', 'Ages 3–5 · 6–8 · 9–12', 'Not sure what your child can do? Ready-filled chore charts for three age groups.', 'age appropriate chores, chores for kids, chore list by age, kids responsibility'],
  ['mandala-coloring-pages', 'Printable Coloring Book: 40 Mandalas', 'Instant download', 'Print single pages or the whole book on Letter or A4. A color test page is included.', 'printable coloring book, mandala book, coloring pages pdf, gift for her'],
  ['kids-chore-reward-charts', 'Kids Chore Money Tracker: Earn, Save, Share', 'Money habits', 'Teach kids about money with a simple tracker for chore earnings.', 'kids money tracker, allowance chart, teach kids money, chore money'],
];

// Batch 16 (Dec 8, 2026): meal planner, 2027 habit tracker and nursery wall art.
const PINS16 = [
  ['habit-tracker-2027', '2027 Habit Tracker Printable', '12 months · dated', 'Track up to 14 habits a month, colour your Year in Pixels and plan weekly wins.', 'habit tracker 2027, habit tracker printable, new year goals, bullet journal ideas'],
  ['meal-planner-grocery-list', 'Weekly Meal Planner with Grocery List', 'Printable', 'Plan breakfast, lunch, dinner and snacks, and write the grocery list on the same page.', 'meal planner printable, weekly meal plan, grocery list, meal prep ideas'],
  ['nursery-wall-art', 'Pastel Nursery Wall Art Set of 6', 'Printable · up to 24x36', 'Moon and stars, hot air balloon, rainbow, little bear, whale and mountains. Gender-neutral.', 'nursery wall art, gender neutral nursery, baby room decor, nursery prints'],
  ['habit-tracker-2027', 'Year in Pixels 2027 Mood Tracker', 'One square a day', 'Colour how each day felt and see your whole year at a glance. Plus monthly habit trackers.', 'year in pixels, mood tracker, journaling ideas, self care 2027'],
  ['meal-planner-grocery-list', 'Grocery List by Store Section', 'Shop faster', 'Produce, dairy, pantry, frozen and more: tick items as they go in the cart.', 'grocery list printable, shopping list, save money on groceries, meal planning'],
  ['nursery-wall-art', 'Dream Big Little One: Moon Nursery Print', 'Soft pastels', 'A sweet moon and stars print for a calm baby room. Part of a set of 6.', 'moon nursery, dream big little one, nursery decor ideas, baby shower gift'],
  ['habit-tracker-2027', 'Habits to Start in January', '20 ideas + tracker', 'Health, mind, money and home habits to pick from, with a tracker for every month of 2027.', 'new year habits, healthy habits, self improvement, goal setting'],
  ['meal-planner-grocery-list', 'Meal Planning to Save Money on Food', 'Plan · shop · waste less', 'A monthly plan, pantry inventory and grocery budget tracker in one printable.', 'save money on food, frugal meal planning, grocery budget, meal plan on a budget'],
  ['nursery-wall-art', 'Kids Room Wall Art: Bear, Whale, Balloon', 'Print at home', 'Cute pastel animals and adventure prints. Download, print and frame.', 'kids room decor, kids wall art, playroom ideas, printable art'],
  ['meal-planner-grocery-list', 'Printable Recipe Cards + Meal Plan', 'Family favourites', 'Keep your best recipes and quick dinners in one place, with a monthly meal calendar.', 'recipe cards printable, family meal plan, dinner ideas, meal planning template'],
];

// Batch 17 (Dec 8, 2026): Christmas coloring, baby shower games, kids birthday games, kindergarten worksheets.
const PINS17 = [
  ['christmas-coloring-pages', 'Christmas Coloring Pages for Kids', '30 printable pages', 'Tree, snowman, stocking, reindeer and more, with big thick lines. Plus 15 festive mandalas.', 'christmas coloring pages, christmas activities for kids, printable coloring, christmas break ideas'],
  ['christmas-coloring-pages', 'Christmas Mandala Coloring Pages', 'For adults too', 'Trees, stars, ornaments and holly in 15 relaxing mandalas. Print at home.', 'christmas mandala, adult coloring christmas, mindful coloring, holiday printables'],
  ['christmas-coloring-pages', 'Quiet Christmas Eve Activity for Kids', 'Print and color', 'Keep little ones busy while dinner cooks: 30 Christmas pictures to color.', 'christmas eve activities, kids christmas crafts, coloring for kids, christmas printables'],
  ['baby-shower-games', 'Baby Shower Games: 9 Printables', 'Gender neutral', 'Guess the Price, baby trivia, 30 gift bingo cards, charades and Wishes for Baby cards.', 'baby shower games, printable baby shower games, gender neutral baby shower, baby shower ideas'],
  ['kids-birthday-party-games', 'Kids Birthday Party Games', 'Ages 5–12', 'Treasure hunt with rhyming clues, trivia, 30 bingo cards, charades and a birthday interview.', 'kids birthday party games, birthday party ideas, party games for kids, birthday printables'],
  ['preschool-kindergarten-worksheets', 'Alphabet Tracing Worksheets A–Z', 'Preschool + kindergarten', 'Big dashed letters, upper and lower case and a word for every letter. Plus numbers 1–20.', 'alphabet tracing, preschool worksheets, kindergarten worksheets, handwriting practice'],
  ['baby-shower-games', 'Guess the Price Baby Shower Game', 'With answer sheet', 'Guests guess the price of 12 baby items. Closest wins! Part of a 9-game bundle.', 'guess the price game, baby shower game ideas, fun baby shower games, baby shower activities'],
  ['kids-birthday-party-games', 'Birthday Treasure Hunt with Rhyming Clues', '12 clues + chart', 'Hide the clues around the house and let the kids find the prize. Easy to set up.', 'birthday scavenger hunt, treasure hunt for kids, indoor party games, birthday ideas'],
  ['preschool-kindergarten-worksheets', 'Number Tracing 1–20 + Counting', 'Ages 3–6', 'Trace numbers and number words, count the pictures and write the answer.', 'number tracing, counting worksheets, preschool math, kindergarten math'],
  ['baby-shower-games', 'Wishes for Baby Cards', 'Keepsake', '40 advice and wish cards for guests to fill in: a sweet keepsake for the parents.', 'wishes for baby, baby shower advice cards, baby shower keepsake, baby shower ideas'],
  ['kids-birthday-party-games', 'Birthday Interview Questions for Kids', 'Time capsule idea', '40 fun question cards for the birthday kid. Keep the answers every year!', 'birthday interview, birthday traditions, kids birthday ideas, birthday questions'],
  ['preschool-kindergarten-worksheets', 'Kindergarten Readiness Worksheets', '59 pages', 'Letters, numbers, counting and shapes, with a certificate at the end. Print at home.', 'kindergarten readiness, homeschool preschool, learning activities, preschool printables'],
];

// Batch 18 (Dec 8, 2026): two ebooks / workbooks.
const PINS18 = [
  ['budget-reset-ebook', 'The 30-Day Budget Reset Workbook', 'Ebook · 43 pages', 'One small money task a day: find your real numbers, build a budget and start an emergency fund.', 'budget workbook, 30 day money challenge, budgeting for beginners, money ebook'],
  ['debt-free-ebook', 'Debt-Free in 12 Months: Workbook', 'Step-by-step plan', 'List your debts, find your extra payment, choose snowball or avalanche and check in monthly.', 'debt free journey, debt payoff plan, pay off debt fast, debt workbook'],
  ['budget-reset-ebook', 'New Year Budget Challenge: 30 Days', 'Start January right', 'A daily checklist and worksheets to reset your money in a month, 10–20 minutes a day.', 'new year budget challenge, january money challenge, budget reset, financial goals 2027'],
  ['debt-free-ebook', 'How to Pay Off Debt in 12 Months', 'Workbook + trackers', 'A clear plan with monthly check-ins and progress trackers you colour in as the balance drops.', 'pay off debt in a year, debt tracker, credit card payoff, money motivation'],
  ['budget-reset-ebook', 'Budgeting Workbook for Beginners', 'Printable or on screen', 'Spending audit, 50/30/20 check, sinking funds and a monthly plan in one simple workbook.', 'budgeting workbook, budget printable, beginner budget, personal finance tips'],
  ['debt-free-ebook', 'Debt Snowball vs Avalanche Workbook', 'With worked example', 'See which method fits you, then plan your payoff order and track every month.', 'debt snowball, debt avalanche, debt payoff worksheet, get out of debt'],
];

// Batch 19 (Dec 15, 2026): evergreen + January pins to keep the queue full at 6 pins a day.
const PINS19 = [
  ['habit-tracker-2027', 'Printable Habit Tracker for January', 'Start 2027 strong', 'Track daily habits for every month of 2027, plus a Year in Pixels mood tracker.', 'habit tracker, january goals, new year habits, printable planner'],
  ['budget-planner', 'Budget Spreadsheet That Does the Math', 'Excel + Google Sheets', 'Enter your income and spending; totals, what is left and savings rate update automatically.', 'budget spreadsheet, google sheets budget, monthly budget, budgeting tips'],
  ['meal-planner-grocery-list', 'Meal Plan for the Week on One Page', 'Save time and money', 'Plan meals and write your grocery list on the same printable page.', 'meal planner, weekly meal plan printable, grocery list, budget meals'],
  ['kids-chore-reward-charts', 'Chore Chart Ideas for Kids by Age', 'Printable pack', 'Ready-filled chore charts for ages 3–5, 6–8 and 9–12, plus reward charts and coupons.', 'chore chart ideas, kids chores, reward chart, parenting printables'],
  ['debt-free-ebook', 'Your Debt-Free Plan for 2027', 'Workbook', 'Step-by-step: list debts, find extra money, pick snowball or avalanche, check in monthly.', 'debt free 2027, debt payoff plan, pay off debt, money goals'],
  ['preschool-kindergarten-worksheets', 'Letter Tracing Worksheets for Preschool', 'A to Z', 'Big dashed letters with upper and lower case practice rows and a word for each letter.', 'letter tracing, preschool printables, abc worksheets, homeschool kindergarten'],
  ['2027-planner', '2027 Planner: Year, Month and Week', 'Digital + printable', 'Hyperlinked pages for iPad plus Letter and A4 printables with goals and habit pages.', '2027 planner, digital planner, printable planner, goodnotes'],
  ['mandala-coloring-pages', 'Relaxing Mandalas to Color This Winter', '40 designs', 'Easy to detailed mandalas for adults and kids. Print and unwind on cold evenings.', 'mandala coloring, winter activities, adult coloring pages, self care'],
  ['savings-goals-tracker', 'Savings Tracker for 12 Goals', 'Spreadsheet', 'Set a target and date for each goal and see how much to save every month.', 'savings tracker, savings goals, money saving challenge, emergency fund'],
  ['budget-reset-ebook', '30-Day Money Reset Challenge', 'Ebook + workbook', 'One small task a day to see your numbers, build a budget and start saving.', 'money challenge, budget reset, january challenge, financial wellness'],
  ['small-business-tracker', 'Bookkeeping Spreadsheet for Small Business', 'Tax-time ready', 'Income and expenses by category with monthly profit and a dashboard.', 'small business bookkeeping, side hustle tracker, expense tracker, freelancer'],
  ['resume-templates', 'New Year, New Job: Resume Templates', 'Word + Google Docs', 'Five one-page resume designs plus matching cover letters. Edit in minutes.', 'resume template, job search 2027, google docs resume, career tips'],
  ['nursery-wall-art', 'Gender-Neutral Nursery Prints', 'Set of 6', 'Soft pastel moon, balloon, rainbow, bear, whale and mountain prints. Print and frame.', 'gender neutral nursery, nursery wall art, baby room ideas, printable art'],
  ['baby-shower-games', 'Fun Baby Shower Games Everyone Can Play', '9 printables', 'Guess the Price, trivia, gift bingo and Wishes for Baby cards for a sweet shower.', 'baby shower games, baby shower ideas, printable games, baby sprinkle'],
  ['kids-birthday-party-games', 'Indoor Birthday Party Games for Kids', 'Winter birthdays', 'Treasure hunt, bingo, charades and more: perfect when it is too cold to play outside.', 'indoor party games, winter birthday party, kids party ideas, birthday games'],
  ['wedding-planner-bundle', 'Engaged? Start Planning Here', 'Wedding planner', 'Budget, guest list, vendors and a dated checklist in one spreadsheet, plus shower games.', 'engagement season, wedding planning, wedding budget, wedding checklist'],
  ['free-wedding-checklist', 'Free Wedding Checklist for Newly Engaged', 'Free printable', '33 tasks from 12 months out to the big day. Perfect for holiday engagements.', 'newly engaged, free wedding checklist, wedding timeline, wedding planning tips'],
  ['boho-wall-art', 'Boho Prints for a Fresh New Year Look', 'Set of 6', 'Warm earth-tone mid-century prints in 5 sizes. Refresh your walls for under $10.', 'boho wall art, home refresh, printable wall art, living room decor'],
  ['word-search-large-print', 'Large Print Word Search for Winter Days', '50 puzzles', 'Big letters and themed lists: a cosy activity for seniors and puzzle lovers.', 'large print word search, puzzles for seniors, winter activities, brain games'],
  ['sudoku-puzzle-book', 'Sudoku for Beginners to Experts', '120 puzzles', 'Every puzzle has one solution. Start easy and work up to expert.', 'sudoku printable, brain games, puzzle book, sudoku for beginners'],
  ['armenian-alphabet-kids', 'Learn the Armenian Alphabet at Home', '39 letters', 'Colouring, tracing, flashcards and a poster for kids learning Armenian.', 'armenian alphabet, learn armenian, armenian for kids, bilingual kids'],
  ['escape-room-clockwork-lab', 'Rainy Day Escape Room for Kids', 'Print and play', 'Six puzzles, hint cards and a certificate. About 45 minutes of brain-teasing fun.', 'escape room for kids, rainy day activities, kids puzzles, family game night'],
  ['free-budget-template', 'Free 50/30/20 Budget Template', 'Free download', 'A one-page budget that compares your spending with the 50/30/20 rule.', 'free budget template, 50 30 20 rule, budget for beginners, free printable'],
  ['money-bundle', 'Organize Your Money in 2027: 5 Tools', 'Save $15', 'Budget, debt payoff, savings, business tracker and planner in one bundle.', 'money organization, finance bundle, budget templates, new year goals'],
  ['mazes-for-kids', 'Mazes for Kids: Quiet Time Activity', '60 mazes', 'Easy to hard mazes for ages 5–10 with solutions. Print and play anywhere.', 'mazes for kids, quiet time activities, kids printables, screen free activities'],
  ['blog:new-year-budget-reset', '7 Steps to a New Year Budget Reset', 'Free guide', 'Total December, rebuild categories, set three goals and automate them.', 'new year budget, budget reset, money tips, january finances'],
  ['blog:small-business-tax-prep-checklist', 'Tax Season Checklist for Freelancers', 'Free guide', 'What to gather before tax time: income, expenses, receipts, mileage and more.', 'tax season checklist, freelancer taxes, self employed, bookkeeping'],
  ['habit-tracker-2027', 'Year in Pixels: Track Your Mood in 2027', 'Printable', 'Colour one square a day and see your year at a glance. Monthly trackers included.', 'year in pixels, mood tracker, bullet journal, journaling'],
  ['meal-planner-grocery-list', 'Grocery Budget Tracker + Meal Planner', 'Spend less on food', 'Plan meals, keep a pantry list and track what you spend on groceries each week.', 'grocery budget, meal planning on a budget, frugal living, save money'],
  ['kids-chore-reward-charts', 'Sticker Reward Chart Printable', '10, 20 or 30 stars', 'Colour a star for every good job, then pick a reward together.', 'sticker chart, reward chart, positive behavior, toddler printables'],
];

// Batch 20 (Dec 26, 2026): 8 new pins for each board whose RSS feed ran out.
const PINS20 = [
  ['resume-templates', 'Resume Template for Your First Job', 'Students + graduates', 'A clean one-page resume you can fill in fast in Word or Google Docs. Includes a matching cover letter.', 'first job resume, student resume, resume template, google docs resume'],
  ['resume-templates', 'Modern Resume That Recruiters Can Skim', 'One page', 'Clear sections, bold headings and room for results. Five designs to choose from.', 'modern resume, resume tips, job application, resume design'],
  ['resume-templates', 'Career Change Resume Template', 'Highlight skills', 'A two-column layout that puts transferable skills first. Edit in minutes.', 'career change, resume template, skills resume, job search tips'],
  ['resume-templates', 'Cover Letter Template That Matches Your Resume', 'Word + Docs', 'Five matching cover letters with a simple structure: why them, why you, next step.', 'cover letter template, cover letter tips, job application, resume'],
  ['resume-templates', 'Executive Resume Template', 'Senior roles', 'A polished layout for managers and leaders, with space for achievements and numbers.', 'executive resume, manager resume, professional resume, career growth'],
  ['resume-templates', 'Minimal Resume Template', 'Clean and simple', 'Lots of white space and an easy-to-read font. Prints perfectly on Letter or A4.', 'minimal resume, simple resume, clean resume template, job hunting'],
  ['resume-templates', 'How to Make a Resume in 15 Minutes', 'Template pack', 'Pick a design, replace the sample text and export to PDF. Five designs included.', 'how to make a resume, resume help, quick resume, job tips'],
  ['resume-templates', 'Resume Templates for Google Docs', 'Free to edit online', 'Open in Google Docs, make a copy and start typing. Also works in Word.', 'google docs resume template, editable resume, resume download, job search'],
  ['wedding-planner-bundle', 'Wedding Budget Breakdown Spreadsheet', 'Excel + Google Sheets', 'See a suggested split for every category and track what is paid and still due.', 'wedding budget breakdown, wedding budget, wedding spreadsheet, wedding planning'],
  ['wedding-planner-bundle', 'Wedding Guest List with RSVP Tracking', 'Up to 300 guests', 'RSVPs, meal choices, tables, gifts and thank-you cards in one sheet.', 'wedding guest list, rsvp tracker, wedding organization, wedding planner'],
  ['free-wedding-checklist', 'Free Wedding Planning Checklist', 'Free printable', 'Every task from 12 months out to the day itself, grouped by month.', 'free wedding checklist, wedding to do list, engaged, wedding timeline'],
  ['wedding-planner-bundle', 'Wedding Vendor Tracker', 'Compare and book', 'Track quotes, deposits and contact details for every vendor in one place.', 'wedding vendors, wedding planning tips, wedding organization, wedding spreadsheet'],
  ['wedding-planner-bundle', 'Just Engaged? Your Wedding Planning Toolkit', 'Spreadsheet + games', 'Budget, guests, vendors, a dated checklist and 9 bridal shower games.', 'just engaged, wedding planning, engagement, wedding planner'],
  ['free-wedding-checklist', '12-Month Wedding Timeline', 'Free download', 'What to book and when: venue, photographer, dress, invitations and more.', 'wedding timeline, wedding planning timeline, wedding checklist printable, bride to be'],
  ['wedding-planner-bundle', 'Bridal Shower Games Everyone Loves', '9 printables', 'Know the Bride, trivia, gift bingo, Purse Hunt and advice cards.', 'bridal shower games, bridal shower ideas, shower printables, bride tribe'],
  ['wedding-planner-bundle', 'Wedding Day Countdown Dashboard', 'Days to go', 'A dashboard that shows days left, budget used, RSVPs and your next tasks.', 'wedding countdown, wedding planner spreadsheet, wedding dashboard, organized bride'],
  ['boho-wall-art', 'Boho Wall Art for a Cosy Living Room', 'Set of 6', 'Sun, rainbow arches, leaves and waves in warm earth tones. Print and frame.', 'boho living room, boho wall art, earthy decor, printable art'],
  ['nursery-wall-art', 'Pastel Nursery Wall Art Set', 'Gender neutral', 'Moon, balloon, rainbow, bear, whale and mountains with sweet quotes.', 'nursery decor, nursery wall art, baby room, pastel nursery'],
  ['boho-wall-art', 'Mid-Century Modern Printable Art', '5 sizes', 'Six abstract prints that work together on a gallery wall. Up to 24x36.', 'mid century modern art, gallery wall, abstract wall art, home decor'],
  ['nursery-wall-art', 'Kids Room Wall Art: Dream Big', 'Printable', 'Soft prints that grow with your child, from nursery to big-kid room.', 'kids room decor, kids wall art, dream big, playroom'],
  ['boho-wall-art', 'Affordable Wall Art: Print at Home', 'Under $10', 'Download, print at home or a print shop and frame. Six designs, five ratios.', 'affordable wall art, printable wall art, budget decor, diy decor'],
  ['nursery-wall-art', 'Whale and Bear Nursery Prints', 'Set of 6', 'Cute animals and adventure prints in gentle pastels.', 'animal nursery, whale nursery, bear nursery, baby shower gift'],
  ['boho-wall-art', 'Gallery Wall Ideas: Earth-Tone Set', 'Mix and match', 'A ready-made set of six prints that look great together.', 'gallery wall ideas, boho prints, wall art set, neutral decor'],
  ['nursery-wall-art', 'Rainbow Nursery Wall Art', 'Printable', 'A calm rainbow and clouds print plus five more to complete the room.', 'rainbow nursery, nursery prints, baby girl nursery, baby boy nursery'],
  ['armenian-alphabet-kids', 'Armenian Alphabet Tracing Pages', 'Ayb, ben, gim', 'Trace all 39 letters with an example word for each. Great for diaspora families.', 'armenian alphabet, armenian letters, learn armenian, armenian kids'],
  ['armenian-alphabet-kids', 'Armenian Flashcards for Kids', 'Printable', 'Cut-out flashcards for every letter of the Armenian alphabet.', 'armenian flashcards, armenian language, bilingual kids, armenian school'],
  ['armenian-alphabet-kids', 'Learn Armenian at Home', 'Colour + trace', 'Colouring, tracing and a poster to help kids learn Hayeren letters.', 'learn armenian, armenian homeschool, armenian culture, heritage language'],
  ['armenian-alphabet-kids', 'Armenian Alphabet Poster', 'All 39 letters', 'A colourful poster for the bedroom or classroom wall.', 'armenian alphabet poster, armenian classroom, armenian gift, armenian kids'],
  ['armenian-alphabet-kids', 'Armenian Saturday School Printables', 'Teacher-friendly', 'Letter pages, flashcards and a certificate for young learners.', 'armenian school, armenian teacher, armenian worksheets, diaspora'],
  ['armenian-alphabet-kids', 'Gift for Armenian Grandkids', 'Printable pack', 'Help little ones learn the alphabet of their grandparents.', 'armenian gift, armenian family, armenian heritage, bilingual'],
  ['mandala-coloring-pages', 'Mandala Coloring Pages for Beginners', 'Bold lines', 'Easy mandalas with big spaces, perfect for relaxing evenings.', 'easy mandala, mandala coloring, beginner coloring, relaxing activities'],
  ['mandala-coloring-pages', 'Detailed Mandalas for Adults', 'Fine-line designs', 'Intricate mandalas for fine-tip pens and coloured pencils.', 'detailed mandala, adult coloring book, intricate coloring, mindfulness'],
  ['mandala-coloring-pages', 'Winter Snowflake Mandalas', '10 designs', 'Snowflake mandalas for cosy winter days and handmade cards.', 'snowflake coloring, winter coloring pages, mandala, winter crafts'],
  ['mandala-coloring-pages', 'Printable Coloring Book: 40 Mandalas', 'Instant download', 'Print one page or the whole book on Letter or A4.', 'printable coloring book, mandala printable, coloring pdf, self care'],
  ['mandala-coloring-pages', 'Coloring as Self-Care', 'New Year habit', 'Ten quiet minutes a day with a mandala and your favourite pens.', 'self care ideas, mindful coloring, new year habits, stress relief'],
  ['mandala-coloring-pages', 'Mandalas for Kids and Grown-Ups', 'All levels', 'Easy, medium and detailed designs so the whole family can colour together.', 'family activities, coloring for kids, mandala art, screen free'],
  ['mandala-coloring-pages', 'Calm-Down Corner Coloring Pages', 'Classroom friendly', 'Simple mandalas that help kids settle and focus.', 'calm down corner, classroom printables, sel activities, mandala for kids'],
  ['mandala-coloring-pages', 'Rainy Day Coloring Pages', 'Print and relax', '40 mandala designs to colour when you can’t go outside.', 'rainy day activities, coloring pages, indoor activities, printable fun'],
  ['kids-chore-reward-charts', 'Chore Chart for Toddlers', 'Ages 3–5', 'Simple chores like making the bed and putting toys away, with sticker boxes.', 'toddler chore chart, chores for toddlers, sticker chart, parenting'],
  ['kids-chore-reward-charts', 'Chore Chart for School-Age Kids', 'Ages 6–8', 'Tidy room, pack the school bag, set the table: a week at a glance.', 'chore chart for kids, kids responsibilities, weekly chores, parenting tips'],
  ['kids-chore-reward-charts', 'Chores for Tweens', 'Ages 9–12', 'Dishwasher, laundry, cooking help and more, with a weekly reward goal.', 'tween chores, chores by age, family chores, responsibility'],
  ['kids-chore-reward-charts', 'Morning Routine Chart for Kids', 'No more nagging', 'Step-by-step checklist from waking up to shoes on.', 'morning routine chart, kids routine, school mornings, printable routine'],
  ['kids-chore-reward-charts', 'Bedtime Routine Chart', 'Calm evenings', 'Bath, pyjamas, teeth, story, lights out: tick each step.', 'bedtime routine chart, kids bedtime, toddler routine, calm evenings'],
  ['kids-chore-reward-charts', 'Family Chore Chart Printable', 'Everyone helps', 'Write a name and a chore on each line and share the work.', 'family chore chart, household chores, chore system, family organization'],
  ['kids-chore-reward-charts', 'Reward Coupons for Kids', '12 coupons', 'Movie night pick, extra story, bake together: rewards kids love.', 'reward coupons, kids rewards, positive reinforcement, sticker chart'],
  ['kids-chore-reward-charts', 'Allowance and Chore Money Tracker', 'Earn · save · share', 'Teach money habits with a simple tracker for chore earnings.', 'kids allowance, money for kids, chore money, financial literacy kids'],
  ['debt-payoff-planner', 'Debt Payoff Spreadsheet: See Your Debt-Free Date', 'Snowball + avalanche', 'Enter your debts and an extra payment; see the month each one is gone.', 'debt payoff spreadsheet, debt free date, debt snowball, pay off debt'],
  ['debt-free-ebook', 'Debt Free in 2027: Workbook', 'Monthly check-ins', 'A 12-month plan with trackers you colour in as balances drop.', 'debt free 2027, debt workbook, debt journey, money goals'],
  ['blog:debt-snowball-vs-avalanche', 'Snowball or Avalanche? Real Example', 'Free guide', 'Five debts, $250 extra: which method is faster and cheaper.', 'debt snowball vs avalanche, debt payoff methods, pay off debt, personal finance'],
  ['debt-payoff-planner', 'Credit Card Payoff Planner', 'Excel + Google Sheets', 'Track every card, rate and payment and watch total interest fall.', 'credit card payoff, credit card debt, payoff planner, debt tracker'],
  ['blog:how-to-pay-off-credit-card-debt-fast', 'How to Pay Off Credit Card Debt Fast', 'Free guide', 'Stop adding, lower the rate, pay extra on one card at a time.', 'pay off credit card debt, debt tips, credit card, money tips'],
  ['debt-free-ebook', 'How to Find Extra Money for Debt', 'Workbook', 'Cut, call, sell and earn: worksheets to build your extra payment.', 'extra money, debt payoff tips, save money, side hustle'],
  ['debt-payoff-planner', 'Debt Payoff Tracker You Will Actually Use', 'Updates as you type', 'Monthly balances, progress bars and a chart of your debt going down.', 'debt tracker, debt payoff chart, debt motivation, budgeting'],
  ['debt-free-ebook', 'After the Holidays: Your Debt Plan', 'January reset', 'List the December spending, pick a method and start paying it down.', 'holiday debt, january budget, debt plan, financial reset'],
  ['small-business-tracker', 'Income and Expense Tracker for Etsy Sellers', 'Excel + Sheets', 'Log sales, fees and supplies and see profit by month.', 'etsy seller spreadsheet, small business tracker, profit tracker, etsy tips'],
  ['blog:small-business-tax-prep-checklist', 'Freelancer Tax Checklist', 'Free guide', 'Income, expenses, receipts, mileage and home office: gather it before tax time.', 'freelancer taxes, tax checklist, self employed, small business taxes'],
  ['small-business-tracker', 'Side Hustle Profit Tracker', 'Simple bookkeeping', 'Ten minutes a week to know exactly what your side hustle earns.', 'side hustle, side hustle tracker, extra income, business spreadsheet'],
  ['blog:track-small-business-income-expenses', 'How to Track Business Expenses', 'Free guide', 'A simple weekly routine for freelancers and small shops.', 'track business expenses, bookkeeping tips, small business finance, freelancer'],
  ['small-business-tracker', 'Bookkeeping Spreadsheet for Freelancers', 'Tax-time ready', 'Categories that match common tax forms, with monthly totals.', 'freelancer bookkeeping, self employed spreadsheet, tax prep, invoices'],
  ['small-business-tracker', 'Small Business Dashboard in Google Sheets', 'Profit at a glance', 'Income, expenses and profit by month with simple charts.', 'small business dashboard, google sheets business, profit and loss, business tools'],
  ['blog:small-business-tax-prep-checklist', 'How Much to Save for Taxes', 'Self-employed tip', 'Set aside part of every payment so tax season is no surprise.', 'save for taxes, self employment tax, freelancer money tips, tax planning'],
  ['small-business-tracker', 'Start 2027 With Organised Business Books', 'New year', 'A fresh tracker for every sale and expense from January 1.', 'new year business, business planning 2027, bookkeeping, small business tips'],
  ['baby-shower-games', 'Printable Baby Shower Games', 'Gender neutral', 'Nine games for a sweet celebration: trivia, bingo, Guess the Price and more.', 'baby shower games, printable games, baby shower ideas, gender neutral'],
  ['baby-shower-games', 'Baby Shower Bingo: 30 Cards', 'Gift bingo', 'Guests mark items as gifts are opened. Every card is different.', 'baby shower bingo, gift bingo, baby shower activities, shower games'],
  ['baby-shower-games', 'Baby Trivia Game with Answers', '40 questions', 'Baby animals, nursery rhymes and fun facts for all guests.', 'baby trivia, baby shower quiz, shower game ideas, baby facts'],
  ['baby-shower-games', 'Advice for Parents Cards', 'Keepsake', 'Guests write wishes and advice for the new family to keep.', 'advice cards, wishes for baby, baby shower keepsake, new parents'],
  ['baby-shower-games', 'Baby Shower Charades and Who Am I?', 'Fun for all ages', 'Acting and guessing cards that get every guest laughing.', 'baby shower charades, party games, baby shower fun, shower ideas'],
  ['baby-shower-games', 'Virtual Baby Shower Games', 'Print or share', 'Trivia, word scramble and Would You Rather work on video calls too.', 'virtual baby shower, online shower games, baby shower ideas, long distance'],
  ['baby-shower-games', 'Baby Word Scramble Game', 'With answers', '25 baby words to unscramble. Quiet, easy and fun.', 'baby word scramble, baby shower printables, shower games, baby sprinkle'],
  ['baby-shower-games', 'Baby Shower Would You Rather', '40 questions', 'Funny parenting questions that start great conversations.', 'would you rather baby shower, baby shower game, icebreaker, shower fun'],
  ['kids-birthday-party-games', 'Birthday Party Games for 7-Year-Olds', 'Print and play', 'Treasure hunt, bingo, charades and more for a fun party at home.', '7th birthday party, kids party games, birthday ideas, party at home'],
  ['kids-birthday-party-games', 'Birthday Bingo for Kids', '30 cards', 'Cake, balloons, presents: every card is different.', 'birthday bingo, kids bingo, party printables, birthday activities'],
  ['kids-birthday-party-games', 'Kids Trivia Party Game', '40 questions', 'Kid-friendly questions about animals, space and more, with answers.', 'kids trivia, trivia for kids, party games, birthday fun'],
  ['kids-birthday-party-games', 'Birthday Interview Questions', 'Yearly tradition', 'Ask the birthday kid 40 fun questions and keep the answers.', 'birthday interview, birthday traditions, birthday questions, memory keeping'],
  ['kids-birthday-party-games', 'Indoor Party Games for Kids', 'Winter birthdays', 'Games that work in a living room when it is too cold outside.', 'indoor party games, winter birthday, kids activities, party ideas'],
  ['kids-birthday-party-games', 'Easy Birthday Party Plan', 'Games done', 'Nine printable games so you can focus on the cake.', 'easy birthday party, birthday planning, party printables, mom hacks'],
  ['kids-birthday-party-games', 'Birthday Charades Cards', '40 cards', 'Act out animals, sports and silly party moments.', 'charades for kids, birthday games, party cards, kids party'],
  ['kids-birthday-party-games', 'Left-Right Birthday Game', 'Pass the prize', 'A funny story that sends a prize around the circle.', 'left right game, pass the gift game, birthday game, party ideas'],
  ['preschool-kindergarten-worksheets', 'Preschool Worksheets: Letters A–Z', 'Ages 3–6', 'Big dashed letters to trace, with a word for every letter.', 'preschool worksheets, letter tracing, abc printables, homeschool preschool'],
  ['preschool-kindergarten-worksheets', 'Number Tracing 1–20', 'Count and write', 'Trace numbers and number words, then count the pictures.', 'number tracing, preschool math, counting worksheets, kindergarten prep'],
  ['preschool-kindergarten-worksheets', 'Shape Tracing Worksheets', 'Circle · square · star', 'Trace and colour shapes to build fine motor skills.', 'shape tracing, fine motor skills, preschool printables, toddler activities'],
  ['preschool-kindergarten-worksheets', 'Kindergarten Readiness Pack', '59 pages', 'Letters, numbers, counting and shapes with a certificate at the end.', 'kindergarten readiness, school readiness, preschool at home, learning printables'],
  ['preschool-kindergarten-worksheets', 'Handwriting Practice for Little Learners', 'Upper + lower case', 'Practice rows with a solid example and letters to trace.', 'handwriting practice, preschool writing, tracing letters, kids learning'],
  ['preschool-kindergarten-worksheets', 'Quiet Time Activities for Preschoolers', 'Print and learn', 'Tracing and counting pages for calm afternoons.', 'quiet time activities, preschool activities, toddler learning, screen free'],
  ['preschool-kindergarten-worksheets', 'Homeschool Preschool Printables', 'Week by week', 'One letter and one number a day keeps learning fun.', 'homeschool preschool, preschool curriculum, learning at home, printables'],
  ['preschool-kindergarten-worksheets', 'Counting Worksheets for Kids', 'Count and write', 'Count stars, circles and squares and write the number.', 'counting worksheets, math for kids, preschool math, kindergarten'],
  ['valentines-day-party-games', 'Valentine’s Day Games for the Classroom', 'Teacher favourite', 'Bingo, word scramble and kindness cards for the whole class.', 'valentines classroom party, valentines games, teacher printables, class party'],
  ['valentines-day-party-games', 'Valentine’s Day Bingo', '30 cards', 'Hearts, cupid, chocolates and more. One winner at a time.', 'valentines bingo, valentines printables, class party games, valentines day'],
  ['valentines-day-party-games', 'Valentine’s Day Trivia for Kids', '40 questions', 'Fun facts about love, legends and traditions around the world.', 'valentines trivia, valentines facts, kids trivia, valentines activities'],
  ['valentines-day-party-games', 'Kindness Cards for Valentine’s Day', '40 prompts', 'Kids finish a kind sentence and give the card to a friend.', 'kindness activities, valentines kindness, sel activities, classroom kindness'],
  ['valentines-day-party-games', 'Valentine’s Scavenger Hunt', 'Love note hunt', '12 rhyming clues that lead to a sweet surprise.', 'valentines scavenger hunt, valentines morning, kids valentines, treasure hunt'],
  ['valentines-day-party-games', 'Galentine’s and Family Valentine Games', 'All ages', 'Who Am I?, charades and Would You Rather for a fun night in.', 'galentines party, valentines family night, valentines party games, game night'],
  ['valentines-day-party-games', 'Valentine’s Word Scramble', 'With answers', '25 Valentine words to unscramble.', 'valentines word scramble, valentines worksheet, class activity, february'],
  ['valentines-day-party-games', 'Easy Valentine’s Party Plan', '9 printable games', 'Everything for a classroom or family party in one download.', 'valentines party ideas, valentines day kids, class party, party printables'],
  ['big-game-football-party-games', 'Football Squares Grid Printable', 'Game day pool', 'A 100-square grid with winners each quarter.', 'football squares, game day pool, football party, big game party'],
  ['big-game-football-party-games', 'Big Game Party Games', '9 printables', 'Squares, predictions, bingo, trivia and charades for your party.', 'big game party, football party games, game day ideas, party printables'],
  ['big-game-football-party-games', 'Game Day Bingo Cards', '30 cards', 'Mark off plays, funny ads and snack moments.', 'game day bingo, football bingo, commercial bingo, party games'],
  ['big-game-football-party-games', 'Football Prediction Sheet', 'Before kickoff', 'Coin toss, first score, halftime leader and more.', 'football predictions, prop sheet, game day party, football fun'],
  ['big-game-football-party-games', 'Football Trivia for Fans', '40 questions', 'Rules and fun facts with an answer key.', 'football trivia, football quiz, game day trivia, sports trivia'],
  ['big-game-football-party-games', 'Game Day Party Checklist', 'Plan ahead', 'What to do a week before, the day before and on game day.', 'game day checklist, party planning, football party ideas, hosting tips'],
  ['big-game-football-party-games', 'Football Party Games for Kids', 'Family friendly', 'Charades, Who Am I? and word scramble for younger fans.', 'football games for kids, family game day, kids party, football fun'],
  ['big-game-football-party-games', 'Host an Easy Football Party', 'Printable kit', 'Games, a squares pool and a checklist in one download.', 'football party, host a party, big game, party printables'],
  ['savings-goals-tracker', 'Savings Goals Spreadsheet', '12 goals', 'Set a target and date; see what to save each month.', 'savings goals, savings spreadsheet, money goals, save money'],
  ['meal-planner-grocery-list', 'Save Money on Groceries with a Meal Plan', 'Printable', 'Plan meals, shop once and waste less food.', 'save money groceries, meal plan, grocery budget, frugal living'],
  ['blog:sinking-funds-explained', 'Sinking Funds Explained', 'Free guide', 'Save a little every month for big yearly costs.', 'sinking funds, budgeting tips, save money, money management'],
  ['savings-goals-tracker', 'Emergency Fund Tracker', 'Start in January', 'Watch your safety net grow with progress bars.', 'emergency fund, savings tracker, financial security, money goals'],
  ['meal-planner-grocery-list', 'Grocery List Printable by Aisle', 'Shop faster', 'Eight store sections with tick boxes.', 'grocery list printable, shopping list, meal planning, save time'],
  ['savings-goals-tracker', 'Vacation Savings Tracker', 'Plan the trip', 'Set a goal and date for your next holiday and track deposits.', 'vacation savings, travel fund, savings challenge, money saving'],
  ['blog:how-much-to-save-each-month-for-a-goal', 'How Much to Save Each Month for a Goal', 'Free guide', 'Simple maths to turn any goal into a monthly amount.', 'how much to save, savings plan, financial goals, budgeting'],
  ['meal-planner-grocery-list', 'Pantry Inventory Printable', 'Use what you have', 'Know what is in the pantry, fridge and freezer before you shop.', 'pantry inventory, kitchen organization, reduce food waste, frugal tips'],
  ['2027-planner', '2027 Digital Planner for iPad', 'Hyperlinked', 'Tap tabs to jump to any month or week. Works in GoodNotes.', '2027 digital planner, ipad planner, goodnotes planner, digital planning'],
  ['habit-tracker-2027', 'Habit Tracker 2027 Printable', '12 months', 'Track up to 14 habits a month and see your progress.', 'habit tracker 2027, habit tracker printable, new year habits, bullet journal'],
  ['2027-planner', 'Printable 2027 Planner', 'Letter + A4', 'Year, month and week pages with goals and habits.', 'printable planner 2027, planner pages, weekly planner, monthly planner'],
  ['habit-tracker-2027', 'Year in Pixels 2027', 'Mood tracker', 'Colour one square a day and see your whole year.', 'year in pixels, mood tracker, journaling, mental health'],
  ['2027-planner', 'Goal Setting Pages for 2027', 'Plan the year', 'Yearly goals, monthly priorities and weekly check-ins.', 'goal setting, new year goals, 2027 goals, planner'],
  ['habit-tracker-2027', 'Habit Ideas for the New Year', '20 ideas', 'Health, mind, money and home habits to pick from.', 'habit ideas, new year resolutions, healthy habits, self improvement'],
  ['2027-planner', '2027 Weekly Planner', 'Plan every week', 'Weekly pages with priorities, to-dos and notes.', 'weekly planner 2027, productivity, planner printable, organization'],
  ['habit-tracker-2027', 'Weekly Habit Tracker Printable', 'Simple circles', 'Fill in a circle each day you do a habit.', 'weekly habit tracker, habit printable, routines, self discipline'],
];

// Batch 21 (Dec 27, 2026): trend printables in the soft aesthetic style.
const PINS21 = [
  ['vision-board-kit-2027', '2027 Vision Board Kit', 'printable · 184 cutouts', 'Board templates, goal pages, affirmations and word cutouts in a soft beige aesthetic. Make your board this weekend.', 'vision board 2027, vision board ideas, manifestation, new year goals'],
  ['vision-board-kit-2027', 'Vision Board Party Printables', 'girls night idea', 'Print the kit, grab magazines and glue sticks and make your 2027 boards together.', 'vision board party, girls night ideas, new year party, vision board kit'],
  ['vision-board-kit-2027', 'Vision Board Words to Print', '120 word cutouts', 'Dream, glow, abundance, travel, soft life: aesthetic words ready to cut and glue.', 'vision board words, vision board cutouts, aesthetic printables, manifest 2027'],
  ['vision-board-kit-2027', 'Affirmation Cards for 2027', '40 cards', 'Soft, beautiful affirmations to stick on your board, mirror or desk.', 'affirmation cards, positive affirmations, manifestation, self love'],
  ['vision-board-kit-2027', 'My Word of the Year', 'start here', 'Pick one word to guide your year, then build your vision board around it.', 'word of the year, new year intentions, goal setting, vision board'],
  ['vision-board-kit-2027', '2027 Bucket List Printable', '50 dreams', 'Write 50 things to do, see and try this year. Part of the vision board kit.', 'bucket list 2027, new year bucket list, goals printable, life goals'],
  ['glow-up-challenge-2027', '30-Day Glow Up Challenge', 'self-care printable', 'One small task a day: water, walks, skincare, journaling and a digital detox.', 'glow up challenge, 30 day challenge, self care ideas, that girl'],
  ['glow-up-challenge-2027', 'Self-Care Menu Printable', '5 minutes to half a day', 'Pick a little treat for your mind and body whenever you need it.', 'self care menu, self care ideas, wellness printable, me time'],
  ['glow-up-challenge-2027', 'Glow Up Habit Tracker', 'water · sleep · skincare', 'Track the small habits that make the biggest difference.', 'habit tracker, glow up tips, wellness tracker, healthy habits'],
  ['glow-up-challenge-2027', 'Your Softest Year Starts Now', 'glow up era', 'A gentle 30-day reset for mind, body, money and home.', 'glow up era, soft life, new year reset, self improvement'],
  ['glow-up-challenge-2027', 'Morning and Night Skincare Routine', 'printable', 'Plan your routine and the products to try, inside the glow-up challenge.', 'skincare routine, skincare printable, self care, beauty routine'],
  ['glow-up-challenge-2027', 'January Reset Checklist', '30 small steps', 'Declutter, hydrate, move and rest: a cosy way to start the year.', 'january reset, new year checklist, self care challenge, wellness'],
  ['reading-journal', 'Reading Journal Printable', 'booktok approved', 'Track every book, write reviews and colour in a 100-book bookshelf.', 'reading journal, booktok, book tracker, reading log'],
  ['reading-journal', '100 Books Challenge', 'colour a spine', 'Colour in a book spine for every book you finish this year.', '100 books challenge, reading challenge 2027, bookshelf tracker, book lover'],
  ['reading-journal', 'Book Review Template', '24 review pages', 'Rating, genre, what you loved and the quote you will never forget.', 'book review template, reading journal ideas, book notes, booktok'],
  ['reading-journal', 'TBR List Printable', 'to be read', 'Keep every recommendation in one cosy list, plus a series tracker.', 'tbr list, to be read, book list, reading goals'],
  ['reading-journal', 'Reading Goals for 2027', 'cosy reading year', 'Set your number, genres to try and reading habits to build.', 'reading goals, reading challenge, book goals 2027, read more books'],
  ['reading-journal', 'Gift for Book Lovers', 'printable journal', 'A reading journal to print and bind: perfect for a bookish friend.', 'gift for book lovers, bookish gifts, reading journal, book club'],
  ['coquette-wall-art', 'Coquette Wall Art Set', 'pink bows · cherries', 'Six soft pink prints for a girly bedroom, dorm or vanity corner.', 'coquette aesthetic, coquette room decor, pink bow, girly room'],
  ['coquette-wall-art', 'Pink Bow Print', 'pretty little things', 'A dreamy pink bow print with sparkles. Part of a set of six.', 'pink bow, bow aesthetic, coquette print, pink wall art'],
  ['coquette-wall-art', 'Cherry On Top Print', 'coquette', 'Cherries with a little pink bow: sweet, simple and so pretty framed.', 'cherry print, cherry aesthetic, kitchen art, coquette decor'],
  ['coquette-wall-art', 'Bonjour Ma Belle Print', 'parisian pink', 'A soft pink French print for your bedroom or vanity.', 'bonjour print, parisian decor, pink aesthetic, girly wall art'],
  ['coquette-wall-art', 'Dorm Room Wall Art', 'print at home', 'Affordable coquette prints you can print and frame in minutes.', 'dorm room decor, dorm wall art, college room, aesthetic room'],
  ['coquette-wall-art', 'Pink Gallery Wall Ideas', 'set of 6', 'Bows, cherries, hearts and gingham that look perfect together.', 'pink gallery wall, gallery wall ideas, coquette room, pink decor'],
];
// Batch 22 (Jan 2, 2027): 6 new pins for every board feed that ran out (not Christmas).
const PINS22 = [
  ['resume-templates', 'Resume Refresh for the New Year', 'January job search', 'Update your resume in one evening with five clean one-page designs.', 'new year resume, job search january, resume refresh, career goals'],
  ['resume-templates', 'ATS-Friendly Resume Template', 'Simple layout', 'Clear headings and a single column that application systems read easily.', 'ats resume, ats friendly resume template, job application tips, resume'],
  ['resume-templates', 'Resume Template for Nurses and Teachers', 'Any career', 'Sections for licences, certifications and experience. Word + Google Docs.', 'nurse resume, teacher resume, resume template, professional resume'],
  ['resume-templates', 'One-Page Resume Examples', '5 designs', 'See how experience, skills and education fit on one page.', 'one page resume, resume examples, resume layout, resume design'],
  ['resume-templates', 'Resume and Cover Letter Set', 'Matching designs', 'Look polished with a resume and cover letter that match.', 'resume and cover letter, matching cover letter, job search, career'],
  ['resume-templates', 'Part-Time Job Resume Template', 'Students + parents', 'Simple resumes for part-time, seasonal and returning-to-work jobs.', 'part time job resume, return to work resume, simple resume, student job'],
  ['wedding-planner-bundle', 'Wedding Planning Spreadsheet for 2027 Brides', 'All-in-one', 'Budget, guests, vendors, checklist and a countdown dashboard.', '2027 wedding, wedding planning spreadsheet, bride to be, wedding organization'],
  ['wedding-planner-bundle', 'Wedding Seating Chart Helper', 'Guest list', 'Assign table numbers next to RSVPs and meal choices.', 'wedding seating chart, guest list tracker, wedding reception, wedding planning'],
  ['free-wedding-checklist', 'Engagement Season Checklist', 'Free printable', 'Just got engaged over the holidays? Start with this 12-month checklist.', 'engagement season, just engaged, wedding checklist free, wedding timeline'],
  ['wedding-planner-bundle', 'Wedding Budget Under $20k', 'Plan it smart', 'A budget sheet with suggested splits so the money goes where it matters.', 'wedding on a budget, budget wedding, wedding budget spreadsheet, affordable wedding'],
  ['wedding-planner-bundle', 'Bridal Shower Game Ideas', '9 printables', 'Know the Bride, gift bingo, advice cards and a Purse Hunt.', 'bridal shower game ideas, bridal shower printables, shower games, bride'],
  ['free-wedding-checklist', 'What to Do First After Getting Engaged', 'Free checklist', 'Budget, guest list, date and venue: the first four steps.', 'after engagement, wedding first steps, engagement tips, wedding planning'],
  ['boho-wall-art', 'Boho Bedroom Wall Art', 'Earth tones', 'Warm sun, arches and leaves prints for a calm bedroom.', 'boho bedroom, bedroom wall art, earthy bedroom, boho decor'],
  ['nursery-wall-art', 'Baby Shower Gift Idea: Nursery Prints', 'Printable', 'A set of six pastel nursery prints to frame as a thoughtful gift.', 'baby shower gift, nursery art gift, new baby gift, nursery prints'],
  ['boho-wall-art', 'Neutral Wall Art Set of 6', 'Printable', 'Soft terracotta, sand and sage prints that go with any room.', 'neutral wall art, terracotta decor, minimalist art, printable set'],
  ['nursery-wall-art', 'Adventure Awaits Nursery Print', 'Pastel mountains', 'A gentle mountain print, part of a six-print nursery set.', 'adventure awaits, mountain nursery, nursery decor, kids room print'],
  ['boho-wall-art', 'Office Wall Art: Calm and Modern', 'Home office', 'Abstract prints that make a home office feel finished.', 'home office decor, office wall art, modern prints, workspace'],
  ['nursery-wall-art', 'Moon and Stars Nursery Art', 'Dream big', 'Sweet moon print for a cosy, calm nursery.', 'moon nursery, stars nursery, dream big little one, nursery print'],
  ['armenian-alphabet-kids', 'Armenian Letters for Little Learners', 'Ages 3–7', 'Colour and trace every letter with a simple example word.', 'armenian letters, armenian for children, learn armenian alphabet, armenian preschool'],
  ['armenian-alphabet-kids', 'Teach Kids Armenian at Home', 'Printable pack', 'Fun, simple pages for parents who want to pass on the language.', 'teach armenian, armenian at home, armenian heritage, bilingual parenting'],
  ['armenian-alphabet-kids', 'Armenian Alphabet Colouring Pages', '39 letters', 'Big letters to colour, plus tracing rows and flashcards.', 'armenian colouring, armenian printables, armenian kids activities, alphabet'],
  ['armenian-alphabet-kids', 'Armenian Classroom Poster', 'Printable', 'The full alphabet on one bright poster for home or school.', 'armenian poster, armenian school, armenian classroom decor, hayeren'],
  ['armenian-alphabet-kids', 'Armenian Flashcards Printable', 'Cut and learn', 'Flashcards for every letter, perfect for games and quick practice.', 'armenian flashcards, armenian learning, language flashcards, kids armenian'],
  ['armenian-alphabet-kids', 'Hayeren for Kids', 'Letters + words', 'A gentle start to reading and writing Armenian.', 'hayeren, armenian language, armenian kids, diaspora families'],
  ['word-search-large-print', 'Word Search Puzzles for Seniors', 'Large print', '50 themed puzzles with big letters and answers.', 'word search for seniors, large print puzzles, brain games, printable word search'],
  ['sudoku-puzzle-book', 'Printable Sudoku Book', '120 puzzles', 'Easy to expert, every puzzle with one solution.', 'sudoku book, printable sudoku, brain teasers, puzzle lovers'],
  ['mazes-for-kids', 'Mazes for Kids Ages 5–10', '60 mazes', 'Easy to hard mazes with solutions for quiet time.', 'mazes for kids, kids activity book, printable mazes, quiet activities'],
  ['puzzle-bundle', 'Puzzle Book Bundle: 230 Puzzles', 'Save $4', 'Word search, sudoku and mazes in one download.', 'puzzle bundle, printable puzzles, activity book, family puzzles'],
  ['free-puzzle-sampler', 'Free Puzzle Printables', 'Try them free', 'Word searches, sudoku and mazes with answers.', 'free puzzles, free printables, free sudoku, free word search'],
  ['escape-room-clockwork-lab', 'Printable Escape Room Game', 'Kids 7–12', 'Six puzzles and a certificate for a family game night.', 'escape room printable, family game night, puzzles for kids, diy escape room'],
  ['mandala-coloring-pages', 'Mandalas for a Calm January', 'Printable', 'Slow down with relaxing mandala coloring pages.', 'calm january, mandala coloring, relaxing printables, mindfulness'],
  ['mandala-coloring-pages', 'Coloring Pages for Adults Printable', '40 designs', 'Easy to detailed mandalas. Print as many as you like.', 'coloring pages for adults, adult coloring printable, mandala designs, stress relief'],
  ['mandala-coloring-pages', 'Mindful Coloring Routine', '10 minutes a day', 'A simple evening ritual: tea, pens and one mandala.', 'mindful coloring, evening routine, self care, relaxing hobby'],
  ['mandala-coloring-pages', 'Mandala Coloring for Kids', 'Easy designs', 'Bold, simple mandalas for little hands.', 'mandala for kids, easy coloring pages, kids printables, calm activities'],
  ['mandala-coloring-pages', 'Winter Coloring Pages', 'Snowflake mandalas', 'Cosy snowflake designs for cold days inside.', 'winter coloring, snowflake mandala, winter printables, cosy activities'],
  ['mandala-coloring-pages', 'Screen-Free Evening Idea', 'Color together', 'Print mandalas for the whole family and switch off the screens.', 'screen free evening, family activities, coloring night, digital detox'],
  ['kids-chore-reward-charts', 'New Year Chore Chart for Kids', 'Fresh start', 'Start the year with a simple chore system the whole family understands.', 'new year chore chart, family routine, kids chores, parenting'],
  ['kids-chore-reward-charts', 'Chore Chart with Stickers', 'Printable', 'Kids put a sticker in each box when a chore is done.', 'sticker chore chart, kids chore chart, reward stickers, toddler chores'],
  ['kids-chore-reward-charts', 'After-School Routine Chart', 'Calm afternoons', 'Snack, homework, tidy up, play: a checklist kids can follow.', 'after school routine, homework routine, kids checklist, routine chart'],
  ['kids-chore-reward-charts', 'Star Reward Chart 30 Stars', 'Big goals', 'For bigger rewards: colour 30 stars to earn it.', 'reward chart 30 stars, star chart, behavior chart, kids motivation'],
  ['kids-chore-reward-charts', 'Kids Responsibility Chart', 'Ages 3–12', 'Age-based chore lists that grow with your kids.', 'responsibility chart, chores by age, kids independence, parenting tips'],
  ['kids-chore-reward-charts', 'Printable Routine Cards for Kids', 'Morning + bedtime', 'Simple routine charts for smoother mornings and calmer nights.', 'routine cards, kids routine printable, morning routine, bedtime routine'],
  ['debt-payoff-planner', 'January Debt Payoff Plan', 'Start now', 'Enter your debts and see your debt-free month in minutes.', 'january debt plan, debt payoff, debt free, new year money'],
  ['debt-free-ebook', 'Debt-Free Workbook for Beginners', '12 months', 'A simple step-by-step plan with monthly check-ins.', 'debt free workbook, beginner debt payoff, debt plan, money workbook'],
  ['debt-payoff-planner', 'Debt Snowball Spreadsheet', 'Smallest first', 'See every payment month by month as the snowball grows.', 'debt snowball spreadsheet, snowball method, pay off debt, debt tracker'],
  ['debt-payoff-planner', 'Debt Avalanche Calculator', 'Highest rate first', 'Compare avalanche and snowball and see the interest you save.', 'debt avalanche, debt calculator, interest savings, pay off debt fast'],
  ['debt-free-ebook', 'Debt Payoff Motivation Trackers', 'Colour as you go', 'Watch balances fall with 10%-step progress trackers.', 'debt payoff tracker, debt motivation, debt free journey, progress tracker'],
  ['blog:how-to-pay-off-credit-card-debt-fast', 'Pay Off Holiday Credit Card Debt', 'Free guide', 'Steps to clear December spending without stress.', 'holiday debt, credit card payoff, january money, debt tips'],
  ['small-business-tracker', 'Business Expense Tracker 2027', 'Fresh start', 'A new tracker for every sale and expense from January 1.', 'business expense tracker, 2027 business, bookkeeping spreadsheet, small business'],
  ['small-business-tracker', 'Profit and Loss Spreadsheet', 'Monthly', 'Income, expenses and profit by month with a dashboard.', 'profit and loss spreadsheet, p&l template, small business finance, business tools'],
  ['blog:small-business-tax-prep-checklist', 'Tax Prep Checklist for Small Business', 'Free guide', 'What to gather before tax season, in one list.', 'tax prep checklist, small business taxes, tax season, freelancer'],
  ['small-business-tracker', 'Simple Bookkeeping for Creatives', 'Artists + makers', 'Track sales, supplies and fees without accounting software.', 'creative business, bookkeeping for artists, maker business, handmade business'],
  ['small-business-tracker', 'Mileage and Expense Log', 'Tax-time ready', 'Keep business expenses organised by category all year.', 'expense log, mileage tracker, business receipts, tax deductions'],
  ['blog:track-small-business-income-expenses', 'Weekly Money Routine for Business Owners', 'Free guide', 'Ten minutes a week keeps your books up to date.', 'business money routine, bookkeeping habit, small business tips, finance routine'],
  ['baby-shower-games', 'Baby Shower Games for Large Groups', '9 printables', 'Bingo, trivia and Guess the Price work for 10 or 50 guests.', 'baby shower games large group, baby shower ideas, shower printables, party games'],
  ['baby-shower-games', 'Gender Neutral Baby Shower Ideas', 'Sage + blue', 'Soft, neutral games for any baby shower.', 'gender neutral baby shower, neutral shower games, baby shower theme, printables'],
  ['baby-shower-games', 'Guess the Price Game', 'Baby items', 'Guests guess the price of 12 baby items. Answer sheet included.', 'guess the price, baby shower game, fun shower games, baby sprinkle'],
  ['baby-shower-games', 'Baby Shower Keepsake Idea', 'Wishes for Baby', '40 wish and advice cards the parents can keep forever.', 'baby shower keepsake, wishes for baby cards, advice cards, baby book'],
  ['baby-shower-games', 'Co-Ed Baby Shower Games', 'Everyone plays', 'Trivia, charades and Would You Rather for mixed groups.', 'coed baby shower, couples shower games, baby shower for dads, party ideas'],
  ['baby-shower-games', 'Baby Sprinkle Games', 'Printable', 'Quick, easy games for a second or third baby celebration.', 'baby sprinkle, sprinkle games, second baby shower, baby party'],
  ['kids-birthday-party-games', 'Birthday Party Games Printable', 'Ages 5–12', 'Nine games so the party runs itself.', 'birthday party games, kids party printables, party planning, birthday ideas'],
  ['kids-birthday-party-games', 'Birthday Scavenger Hunt Clues', 'Rhyming clues', 'Hide 12 clues around the house; the last one finds the prize.', 'birthday scavenger hunt, treasure hunt clues, kids party games, indoor games'],
  ['kids-birthday-party-games', 'Sleepover Party Games', 'Printable', 'Would You Rather, charades and bingo for a fun sleepover.', 'sleepover games, slumber party ideas, kids sleepover, party printables'],
  ['kids-birthday-party-games', 'Birthday Party on a Budget', 'Print the games', 'Nine printable games keep the fun high and the cost low.', 'budget birthday party, cheap party ideas, kids party games, frugal party'],
  ['kids-birthday-party-games', 'Classroom Birthday Activity', 'Teachers', 'Birthday interview cards and bingo for a class celebration.', 'classroom birthday, teacher birthday ideas, class party, birthday activity'],
  ['kids-birthday-party-games', 'Birthday Time Capsule Questions', 'Keep every year', 'Ask the same 40 questions each birthday and compare answers.', 'birthday time capsule, birthday questions, memory keeping, kids traditions'],
  ['preschool-kindergarten-worksheets', 'Alphabet Tracing Printables', 'A to Z', 'Big dashed letters, upper and lower case, a word for each letter.', 'alphabet tracing printables, abc worksheets, letter practice, preschool'],
  ['preschool-kindergarten-worksheets', 'Preschool Learning at Home', '59 pages', 'Letters, numbers, counting and shapes in one pack.', 'preschool at home, learning printables, homeschool preschool, toddler learning'],
  ['preschool-kindergarten-worksheets', 'Numbers 1–20 Worksheets', 'Trace + count', 'Trace numbers and number words and count pictures.', 'numbers 1 20, number worksheets, counting practice, preschool math'],
  ['preschool-kindergarten-worksheets', 'Fine Motor Tracing Pages', 'Shapes + letters', 'Tracing pages that build pencil control.', 'fine motor activities, tracing pages, pre writing, preschool skills'],
  ['preschool-kindergarten-worksheets', 'Kindergarten Prep Printables', 'Get ready', 'Everything to practise before the first day of school.', 'kindergarten prep, school readiness, preschool worksheets, kindergarten'],
  ['preschool-kindergarten-worksheets', 'Rainy Day Learning Activities', 'Print and play', 'Tracing, counting and shapes for indoor days.', 'rainy day activities, indoor learning, preschool printables, kids worksheets'],
  ['valentines-day-party-games', 'Valentine’s Class Party Kit', 'Printable', 'Bingo, trivia, scramble and kindness cards for the whole class.', 'valentines class party, valentines classroom, teacher valentines, class activities'],
  ['valentines-day-party-games', 'Valentine’s Games for Kids', '9 games', 'Scavenger hunt, bingo, charades and more.', 'valentines games for kids, kids valentines, valentines printables, february activities'],
  ['valentines-day-party-games', 'Valentine’s Day Family Night', 'Game night', 'Trivia, Would You Rather and a Left-Right game for the whole family.', 'valentines family night, family game night, valentines ideas, kids valentines'],
  ['valentines-day-party-games', 'Valentine Kindness Challenge', 'Classroom SEL', '40 compliment prompts kids give to each other.', 'kindness challenge, valentines sel, classroom kindness, compliment cards'],
  ['valentines-day-party-games', 'Valentine Bingo Printable', '30 cards', 'Different cards for every player and a caller sheet.', 'valentine bingo printable, bingo cards, valentines party games, class bingo'],
  ['valentines-day-party-games', 'Valentine’s Morning Surprise Hunt', 'Rhyming clues', 'Twelve clues lead kids to a sweet Valentine surprise.', 'valentines surprise, valentines hunt, valentines morning ideas, kids treasure hunt'],
  ['big-game-football-party-games', 'Football Squares Template', 'Printable', 'A 100-square grid with quarter-by-quarter winners.', 'football squares template, football pool, game day squares, big game party'],
  ['big-game-football-party-games', 'Big Game Bingo', '30 cards', 'Plays, commercials and snacks for fans and non-fans.', 'big game bingo, football bingo cards, commercial bingo, party game'],
  ['big-game-football-party-games', 'Game Day Prediction Cards', 'Before kickoff', 'Guests predict the coin toss, first score and more.', 'prediction cards, football predictions, game day games, party ideas'],
  ['big-game-football-party-games', 'Football Party Ideas for Families', 'Kids too', 'Games that keep kids busy while adults watch the game.', 'football party ideas, family game day, kids football games, party printables'],
  ['big-game-football-party-games', 'Big Game Watch Party Kit', 'Printable', 'Squares, predictions, trivia and a party checklist.', 'watch party, big game kit, football party kit, game day'],
  ['big-game-football-party-games', 'Football Trivia Night', '40 questions', 'Host a trivia round at halftime with an answer key.', 'football trivia night, trivia questions, halftime games, sports quiz'],
  ['reading-journal', 'Cosy Reading Journal', 'Printable', 'Track books, reviews and quotes in a soft beige journal.', 'cosy reading, reading journal printable, book journal, bookish aesthetic'],
  ['reading-journal', 'Book Tracker 2027', 'Monthly log', 'Log every book you read this year, month by month.', 'book tracker 2027, reading log, reading goals, books to read'],
  ['reading-journal', 'Book Club Notes Printable', 'Discuss', 'Questions, thoughts and next picks for your book club.', 'book club notes, book club ideas, reading group, book discussion'],
  ['reading-journal', 'Series Tracker for Readers', 'Never lose your place', 'Track which book of every series you are on.', 'series tracker, book series, reading journal ideas, fantasy books'],
  ['reading-journal', 'Favourite Quotes Journal Pages', 'Bookish', 'Keep the lines you never want to forget.', 'book quotes, quote journal, reading journal pages, booktok'],
  ['reading-journal', 'Year in Books Wrap-Up', 'Reading recap', 'Favourite book, biggest surprise and most tears: your reading year.', 'reading wrap up, year in books, reading recap, book lover'],
  ['coquette-wall-art', 'Coquette Bedroom Decor', 'Printable art', 'Pink bows, cherries and hearts for a dreamy bedroom.', 'coquette bedroom, coquette decor, pink bedroom ideas, girly room'],
  ['coquette-wall-art', 'Pink Aesthetic Wall Prints', 'Set of 6', 'Soft pink prints to frame for your room or vanity.', 'pink aesthetic, pink wall prints, aesthetic room, printable art'],
  ['coquette-wall-art', 'Bow Aesthetic Print', 'Coquette', 'A sweet ribbon print to add a soft touch to any wall.', 'bow aesthetic, ribbon print, coquette art, pink bow'],
  ['coquette-wall-art', 'Heart and Pearls Print', 'You are so loved', 'A romantic pink heart with pearls for Valentine’s or every day.', 'heart print, pearls aesthetic, valentines decor, romantic wall art'],
  ['coquette-wall-art', 'Gingham Bow Wall Art', 'Soft girl era', 'Pink gingham and a big bow: a cute, cosy print.', 'gingham print, soft girl aesthetic, pink gingham, cute wall art'],
  ['coquette-wall-art', 'Vanity Wall Art Ideas', 'Printable', 'Bonjour, bows and cherries for your beauty corner.', 'vanity decor, beauty room, vanity wall art, coquette vanity'],
];
const AESTHETIC = new Set(['vision-board-kit-2027', 'glow-up-challenge-2027', 'reading-journal', 'coquette-wall-art']);

const THEMES = [
  { bg: '#EEF4F0', ink: '#1F2A37', accent: '#2F7D5B', band: '#2F7D5B', bandInk: '#FFFFFF' },
  { bg: '#FBF3E8', ink: '#2B2118', accent: '#B5622E', band: '#2B2118', bandInk: '#FBF3E8' },
  { bg: '#1F2A37', ink: '#FFFFFF', accent: '#8FD3AE', band: '#8FD3AE', bandInk: '#1F2A37' },
  { bg: '#F1EEF8', ink: '#251F3A', accent: '#5B4B9A', band: '#5B4B9A', bandInk: '#FFFFFF' },
];

function aestheticHtml(pin, i) {
  const [ref, headline, kicker] = pin;
  const p = data.products.find((x) => x.id === ref);
  const img = 'data:image/png;base64,' + fs.readFileSync(path.join(ROOT, 'site', 'img', ref + '.png')).toString('base64');
  const bg = ['#F7F1EA', '#FAF0EE', '#F3ECE4'][i % 3];
  const acc = ref === 'coquette-wall-art' ? '#C25C78' : ['#B98A7E', '#C27A86', '#8C6E5D'][i % 3];
  return `<!doctype html><html><head><meta charset="utf-8"><style>
*{box-sizing:border-box;margin:0}body{width:1000px;height:1500px;background:${bg};font-family:'Liberation Sans',sans-serif;color:#3D3431;overflow:hidden;position:relative}
.k{position:absolute;left:0;right:0;top:96px;text-align:center;font-size:24px;letter-spacing:.34em;text-transform:uppercase;color:#9A8B80}
h1{position:absolute;left:70px;right:70px;top:150px;text-align:center;font-family:'FreeSerif',serif;font-style:italic;font-weight:400;font-size:${headline.length > 30 ? 92 : 108}px;line-height:1.02}
.shot{position:absolute;left:60px;right:60px;bottom:230px;height:720px;border-radius:40px;overflow:hidden;box-shadow:0 30px 70px rgba(61,52,49,.18)}
.shot img{position:absolute;left:-700px;top:-150px;width:1600px}
.pill{position:absolute;left:0;right:0;bottom:96px;text-align:center}
.pill b{display:inline-block;background:${acc};color:#fff;font-family:'FreeSerif',serif;font-style:italic;font-weight:400;font-size:40px;padding:14px 40px;border-radius:999px}
.pill span{display:block;margin-top:14px;font-size:20px;letter-spacing:.28em;text-transform:uppercase;color:#9A8B80}
</style></head><body><div class="k">${kicker}</div><h1>${headline}</h1>
<div class="shot"><img src="${img}"></div>
<div class="pill"><b>instant download · $${p.price}</b><span>Penny &amp; Plan · penny-and-plan.pages.dev</span></div></body></html>`;
}

function html(pin, i) {
  const [ref, headline, kicker] = pin;
  if (AESTHETIC.has(ref)) return aestheticHtml(pin, i);
  const t = THEMES[i % THEMES.length];
  const pid = ref.startsWith('blog:') ? null : ref;
  const imgId = pid || BLOG_PRODUCT[ref.slice(5)];
  const img = 'data:image/png;base64,' + fs.readFileSync(path.join(ROOT, 'site', 'img', imgId + '.png')).toString('base64');
  const p = pid && data.products.find((x) => x.id === pid);
  const bottom = !pid ? 'Free guide · read on the blog' : p.price ? `Instant download · $${p.price}` : 'Free download';
  return `<!doctype html><html><head><meta charset="utf-8"><style>
*{box-sizing:border-box;margin:0}body{width:1000px;height:1500px;background:${t.bg};font-family:Inter,system-ui,sans-serif;color:${t.ink};overflow:hidden;position:relative}
.k{position:absolute;left:70px;top:90px;font-size:30px;font-weight:700;letter-spacing:.06em;text-transform:uppercase;color:${t.accent}}
h1{position:absolute;left:70px;right:70px;top:150px;font-size:${headline.length > 38 ? 78 : 90}px;line-height:1.04;font-weight:800;letter-spacing:-.02em}
.shot{position:absolute;left:70px;right:70px;bottom:250px;height:760px;border-radius:26px;overflow:hidden;box-shadow:0 30px 60px rgba(0,0,0,.22);background:#fff}
.shot img{position:absolute;width:1580px;left:-730px;top:-100px}
.band{position:absolute;left:0;right:0;bottom:0;height:190px;background:${t.band};color:${t.bandInk};display:flex;flex-direction:column;justify-content:center;padding:0 70px}
.band b{font-size:40px;font-weight:800}.band span{font-size:28px;opacity:.85;margin-top:6px}
</style></head><body><div class="k">${kicker}</div><h1>${headline}</h1>
<div class="shot"><img src="${img}" style="${imgId === 'money-bundle' ? 'left:-560px;top:-60px' : ''}"></div>
<div class="band"><b>${bottom}</b><span>Penny &amp; Plan · penny-and-plan.pages.dev</span></div></body></html>`;
}

(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1000, height: 1500 }, deviceScaleFactor: 1 });
  const rows = [];
  const ALL = [...PINS, ...PINS2, ...PINS3, ...PINS4, ...PINS5, ...PINS6, ...PINS7, ...PINS8, ...PINS9, ...PINS10, ...PINS11, ...PINS12, ...PINS13, ...PINS14, ...PINS15, ...PINS16, ...PINS17, ...PINS18, ...PINS19, ...PINS20, ...PINS21, ...PINS22];
  for (let i = 0; i < ALL.length; i++) {
    const [ref, headline, , description, keywords] = ALL[i];
    const file = `pin-${String(i + 1).padStart(2, '0')}-${ref.replace('blog:', '')}.jpg`;
    await page.setContent(html(ALL[i], i), { waitUntil: 'load' });
    await page.screenshot({ path: path.join(OUT, file), type: 'jpeg', quality: 86 });
    const isBlog = ref.startsWith('blog:');
    const link = isBlog ? `${SITE}/blog/${ref.slice(5)}.html` : `${SITE}/p/${ref}.html`;
    const board = BOARDS[isBlog ? BLOG_PRODUCT[ref.slice(5)] : ref];
    rows.push({ title: headline, media: IMG_BASE + file, board, description, link: `${link}?utm_source=pinterest&utm_medium=pin&utm_campaign=pin${i + 1}`, keywords });
  }
  await browser.close();
  // Batch 19 rows are set aside so the earlier batch maths (counted from the end of rows) stays the same.
  const r22 = rows.splice(rows.length - PINS22.length);
  const r21 = rows.splice(rows.length - PINS21.length);
  const r20 = rows.splice(rows.length - PINS20.length);
  const r19 = rows.splice(rows.length - PINS19.length);
  // Batch 1: interleave so consecutive pins show different products.
  const old = rows.slice(0, PINS.length);
  const order1 = [];
  for (let k = 0; k < 4; k++) for (let j = k; j < old.length; j += 4) order1.push(old[j]);
  // Batch 2 was added after pin #1 was published. pins.json order must never change for pins already
  // sent (the worker keeps an index), so they stay first; new pins then alternate with the rest.
  const SENT_BEFORE_BATCH2 = 1;
  const fresh = rows.slice(PINS.length, PINS.length + PINS2.length);
  const rest = order1.slice(SENT_BEFORE_BATCH2);
  const order = order1.slice(0, SENT_BEFORE_BATCH2);
  while (fresh.length || rest.length) { if (fresh.length) order.push(fresh.shift()); if (rest.length) order.push(rest.shift()); }
  // Batch 3 (puzzle books) was added after SENT_BEFORE_BATCH3 pins had been published; same rule:
  // never reorder what was already sent, then alternate the new pins with the remaining queue.
  const SENT_BEFORE_BATCH3 = 3;
  const fresh3 = rows.slice(PINS.length + PINS2.length, PINS.length + PINS2.length + PINS3.length);
  const rest3 = order.splice(SENT_BEFORE_BATCH3);
  while (fresh3.length || rest3.length) { if (rest3.length) order.push(rest3.shift()); if (fresh3.length) order.push(fresh3.shift()); }
  // Batch 4 (Christmas games) after SENT_BEFORE_BATCH4 pins: seasonal, so a new pin comes first in every pair.
  const SENT_BEFORE_BATCH4 = 5;
  const fresh4 = rows.slice(PINS.length + PINS2.length + PINS3.length, PINS.length + PINS2.length + PINS3.length + PINS4.length);
  const rest4 = order.splice(SENT_BEFORE_BATCH4);
  while (fresh4.length || rest4.length) { if (fresh4.length) order.push(fresh4.shift()); if (rest4.length) order.push(rest4.shift()); }
  // Batch 5 (Thanksgiving) after SENT_BEFORE_BATCH5 pins: seasonal, new pin first in every pair.
  const SENT_BEFORE_BATCH5 = 7;
  const fresh5 = rows.slice(PINS.length + PINS2.length + PINS3.length + PINS4.length, PINS.length + PINS2.length + PINS3.length + PINS4.length + PINS5.length);
  const rest5 = order.splice(SENT_BEFORE_BATCH5);
  while (fresh5.length || rest5.length) { if (fresh5.length) order.push(fresh5.shift()); if (rest5.length) order.push(rest5.shift()); }
  // Batch 6 (murder mystery): one every 3 pins after the first unsent Thanksgiving pin, so Thanksgiving still leads.
  const SENT_BEFORE_BATCH6 = 8;
  const fresh6 = rows.slice(PINS.length + PINS2.length + PINS3.length + PINS4.length + PINS5.length, PINS.length + PINS2.length + PINS3.length + PINS4.length + PINS5.length + PINS6.length);
  const rest6 = order.splice(SENT_BEFORE_BATCH6);
  while (fresh6.length || rest6.length) { if (fresh6.length) order.push(fresh6.shift()); for (let k = 0; k < 2 && rest6.length; k++) order.push(rest6.shift()); }
  // Batch 7 (New Year's Eve): one every 3 pins starting at queue position 28.
  const START7 = 28;
  const fresh7 = rows.slice(PINS.length + PINS2.length + PINS3.length + PINS4.length + PINS5.length + PINS6.length, PINS.length + PINS2.length + PINS3.length + PINS4.length + PINS5.length + PINS6.length + PINS7.length);
  const rest7 = order.splice(START7);
  while (fresh7.length || rest7.length) { if (fresh7.length) order.push(fresh7.shift()); for (let k = 0; k < 2 && rest7.length; k++) order.push(rest7.shift()); }
  // Batch 8 (escape room): one every 6 pins from queue position 16.
  const START8 = 16;
  const fresh8 = rows.slice(PINS.length + PINS2.length + PINS3.length + PINS4.length + PINS5.length + PINS6.length + PINS7.length, PINS.length + PINS2.length + PINS3.length + PINS4.length + PINS5.length + PINS6.length + PINS7.length + PINS8.length);
  const rest8 = order.splice(START8);
  while (fresh8.length || rest8.length) { if (fresh8.length) order.push(fresh8.shift()); for (let k = 0; k < 5 && rest8.length; k++) order.push(rest8.shift()); }
  // Batch 9 (resume, wall art, Armenian): one every 3 pins from queue position 12.
  const START9 = 12;
  const fresh9 = rows.slice(PINS.length + PINS2.length + PINS3.length + PINS4.length + PINS5.length + PINS6.length + PINS7.length + PINS8.length, PINS.length + PINS2.length + PINS3.length + PINS4.length + PINS5.length + PINS6.length + PINS7.length + PINS8.length + PINS9.length);
  const rest9 = order.splice(START9);
  while (fresh9.length || rest9.length) { if (fresh9.length) order.push(fresh9.shift()); for (let k = 0; k < 2 && rest9.length; k++) order.push(rest9.shift()); }
  // Batch 10 (wedding): one every 5 pins from queue position 14.
  const START10 = 14;
  const fresh10 = rows.slice(PINS.length + PINS2.length + PINS3.length + PINS4.length + PINS5.length + PINS6.length + PINS7.length + PINS8.length + PINS9.length, PINS.length + PINS2.length + PINS3.length + PINS4.length + PINS5.length + PINS6.length + PINS7.length + PINS8.length + PINS9.length + PINS10.length);
  const rest10 = order.splice(START10);
  while (fresh10.length || rest10.length) { if (fresh10.length) order.push(fresh10.shift()); for (let k = 0; k < 4 && rest10.length; k++) order.push(rest10.shift()); }
  // Batch 11 + seasonal push (Nov 11): 11 pins were already sent. Add the free downloads, then move
  // Thanksgiving and Christmas/New Year pins to the front of the unsent queue while people search for them.
  const START11 = 11;
  const at11 = rows.length - PINS18.length - PINS11.length - PINS12.length - PINS13.length - PINS14.length - PINS15.length - PINS16.length - PINS17.length;
  order.push(...rows.slice(at11, at11 + PINS11.length + PINS12.length));
  const unsent = order.splice(START11);
  const kind = (r) => /thanksgiving/i.test(r.link + r.title) ? 'T'
    : /christmas|mistletoe|new-years|holiday|xmas/i.test(r.link + r.title) ? 'X' : 'O';
  const q = { T: unsent.filter((r) => kind(r) === 'T'), X: unsent.filter((r) => kind(r) === 'X'), O: unsent.filter((r) => kind(r) === 'O') };
  const rank = (r) => (/\/p\/free-/.test(r.link) ? 2 : /mega-bundle/.test(r.link) ? 1 : 0);
  for (const k of 'TXO') q[k].sort((a, b) => rank(b) - rank(a));
  // Thanksgiving first (every 2nd pin) until it runs out, Christmas/NYE in 2 of every 3 pins after that.
  const pattern = () => (q.T.length ? ['T', 'X', 'T', 'O'] : ['X', 'X', 'O']);
  while (q.T.length || q.X.length || q.O.length) {
    for (const k of pattern()) {
      const src = q[k].length ? q[k] : (q.X.length ? q.X : (q.O.length ? q.O : q.T));
      if (src.length) order.push(src.shift());
    }
  }
  // Batch 13: Valentine's / game day pins go to the end of the queue.
  // Batch 14 (New Year money) is mixed in: 1 Valentine/game-day pin, then 2 New Year money pins.
  const v13 = rows.slice(at11 + PINS11.length + PINS12.length, at11 + PINS11.length + PINS12.length + PINS13.length);
  const n14 = rows.slice(rows.length - PINS18.length - PINS14.length - PINS15.length - PINS16.length - PINS17.length, rows.length - PINS18.length - PINS15.length - PINS16.length - PINS17.length);
  while (v13.length || n14.length) { if (v13.length) order.push(v13.shift()); for (let k = 0; k < 2 && n14.length; k++) order.push(n14.shift()); }
  // Batch 15: one coloring / chore pin every 3 pins from queue position 80 (79 were sent when this was set).
  const START15 = 80;
  const f15 = rows.slice(rows.length - PINS18.length - PINS15.length - PINS16.length - PINS17.length, rows.length - PINS18.length - PINS16.length - PINS17.length);
  const r15 = order.splice(START15);
  while (f15.length || r15.length) { if (f15.length) order.push(f15.shift()); for (let k = 0; k < 2 && r15.length; k++) order.push(r15.shift()); }
  // Batch 16: one meal / habit / nursery pin every 3 pins from position 120 (119 were sent when this was set).
  const START16 = 120;
  const f16 = rows.slice(rows.length - PINS18.length - PINS16.length - PINS17.length, rows.length - PINS18.length - PINS17.length);
  const r16 = order.splice(START16);
  while (f16.length || r16.length) { if (f16.length) order.push(f16.shift()); for (let k = 0; k < 2 && r16.length; k++) order.push(r16.shift()); }
  // Batch 17: Christmas coloring pins every 3rd pin from 120; the rest (new boards) every 3rd pin from 132.
  const f17 = rows.slice(rows.length - PINS17.length - PINS18.length, rows.length - PINS18.length);
  const xmas17 = f17.filter((r) => /christmas-coloring/.test(r.link));
  const later17 = f17.filter((r) => !/christmas-coloring/.test(r.link));
  for (const [start, fresh] of [[132, later17], [120, xmas17]]) {
    const rest = order.splice(start);
    while (fresh.length || rest.length) { if (fresh.length) order.push(fresh.shift()); for (let k = 0; k < 2 && rest.length; k++) order.push(rest.shift()); }
  }
  // Batch 18: one ebook pin every 3 pins from position 124.
  const f18 = rows.slice(rows.length - PINS18.length);
  const r18 = order.splice(124);
  while (f18.length || r18.length) { if (f18.length) order.push(f18.shift()); for (let k = 0; k < 2 && r18.length; k++) order.push(r18.shift()); }
  // Batch 19 is appended: rows of earlier batches are matched by image file, so they keep their positions.
  const f19 = r19;
  const queued = new Set(order.map((r) => r.media));
  order.splice(order.length, 0, ...f19.filter((r) => !queued.has(r.media)));
  order.push(...r20);  // Batch 20 is appended after batch 19
  order.push(...r21);  // Batch 21 after that
  order.push(...r22);  // Batch 22
  fs.writeFileSync(path.join(OUT, 'pins.json'), JSON.stringify(order.map((r) => ({
    title: r.title, description: r.description, link: r.link, image_url: r.media, board: r.board,
    alt_text: r.title + ' - ' + r.description.split('. ')[0] + '.', keywords: r.keywords,
  })), null, 1) + '\n');
  console.log(`wrote ${rows.length} pins to ${OUT}`);
})();
