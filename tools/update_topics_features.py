import csv, re
from pathlib import Path
from urllib.parse import quote_plus
BASE=Path(__file__).resolve().parents[1]; DATA=BASE/'data'
def slug(s): return re.sub(r'[^a-z0-9]+','-',s.lower()).strip('-')
def read(name):
    with open(DATA/name,encoding='utf-8') as f: return list(csv.DictReader(f))
def write(name,rows):
    fields=[]
    for r in rows:
        for k in r:
            if k not in fields: fields.append(k)
    with open(DATA/name,'w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=fields); w.writeheader(); w.writerows(rows)

topics=read('topics.csv'); seen={r['topic'].lower() for r in topics}
EXTRA={
"Excel Functions for Finance":"SUMIFS;COUNTIFS;AVERAGEIFS;XLOOKUP;INDEX and MATCH;VLOOKUP;HLOOKUP;IF and nested IF;IFS function;SUMPRODUCT;NPV function;XNPV function;IRR function;XIRR function;PMT function;PV function;FV function;RATE function;NPER function;IPMT and PPMT;SLN depreciation;DB depreciation;DDB depreciation;EFFECT and NOMINAL;YEARFRAC;EDATE and EOMONTH;NETWORKDAYS;WORKDAY;TEXT function;LEFT RIGHT MID;TRIM and CLEAN;SUBSTITUTE;CONCAT and TEXTJOIN;UNIQUE function;FILTER function;SORT function;SEQUENCE function;LET function;LAMBDA function;PivotTable calculated fields;PivotChart;Slicers and timelines;Data validation;Conditional formatting;Goal Seek;Scenario Manager;Data Table sensitivity;Solver basics;Power Query merge queries;Power Query append queries;Power Query unpivot",
"Power BI and DAX":"DAX CALCULATE;DAX FILTER;DAX ALL and ALLEXCEPT;DAX RELATED;DAX SUMX;DAX AVERAGEX;DAX COUNTROWS;DAX DISTINCTCOUNT;DAX DIVIDE;DAX IF and SWITCH;DAX DATEADD;DAX SAMEPERIODLASTYEAR;DAX TOTALYTD;DAX RANKX;DAX TOPN;DAX VALUES;DAX SELECTEDVALUE;DAX HASONEVALUE;DAX USERELATIONSHIP;DAX CROSSFILTER;Star schema modelling;Fact and dimension tables;Date table in Power BI;Row level security;Bookmarks in Power BI;Drillthrough in Power BI;Tooltips in Power BI;Incremental refresh;Power BI gateway;DAX variables;Measure branching;Calculation groups;Field parameters;Composite models;DirectQuery vs Import",
"SQL for Finance":"SQL SELECT and WHERE;SQL GROUP BY;SQL HAVING;SQL INNER JOIN;SQL LEFT JOIN;SQL UNION;SQL CASE WHEN;SQL subqueries;SQL CTE;SQL window functions;SQL ROW_NUMBER;SQL RANK and DENSE_RANK;SQL LAG and LEAD;SQL running total;SQL pivot with CASE;SQL date functions;SQL string functions;SQL aggregate functions;SQL DISTINCT;SQL ORDER BY and LIMIT;SQL INSERT UPDATE DELETE;SQL CREATE TABLE;SQL views;SQL indexes basics;SQL data types;SQL NULL handling;SQL duplicate detection;SQL reconciliation query",
"Python for Finance":"Python variables and data types;Python lists and dictionaries;Python loops;Python functions;Pandas read CSV;Pandas read Excel;Pandas filtering;Pandas groupby;Pandas merge;Pandas pivot table;Pandas date handling;Pandas missing values;Matplotlib line chart;Matplotlib bar chart;NumPy arrays;Financial calculations in Python;Monte Carlo in Python;Web data with requests basics;Excel automation with openpyxl;Streamlit basics",
"Financial Ratios":"Current ratio;Quick ratio;Cash ratio;Debt equity ratio;Debt ratio;Interest coverage ratio;Debt service coverage ratio;Gross profit margin;Operating profit margin;Net profit margin;Return on assets;Return on equity;Return on capital employed;Return on invested capital;Asset turnover ratio;Inventory turnover ratio;Receivables turnover ratio;Payables turnover ratio;Working capital turnover;Earnings per share;Dividend payout ratio;Dividend yield;Price earnings ratio;Price to book ratio;Enterprise value to EBITDA;Operating cash flow ratio;Free cash flow yield;Cash conversion cycle;Days sales outstanding;Days inventory outstanding;Days payables outstanding;Equity multiplier;DuPont analysis;Altman Z score;Beneish M score basics",
"Income Tax India Sections":"Section 2 definitions income tax;Section 5 scope of total income;Section 6 residence in India;Section 9 income deemed to accrue in India;Section 10 exempt incomes;Section 14 heads of income;Section 15 salary charge;Section 17 salary definition;Section 22 house property charge;Section 28 business income charge;Section 32 depreciation;Section 36 other deductions business;Section 37 general business expenditure;Section 40 disallowances;Section 43B payments on actual basis;Section 44AD presumptive taxation;Section 44ADA presumptive profession;Section 45 capital gains charge;Section 47 transactions not regarded as transfer;Section 48 capital gains computation;Section 54 exemption residential house;Section 54EC capital gain bonds;Section 54F exemption other assets;Section 56 other sources;Section 64 clubbing;Section 70 set off losses;Section 71 inter head set off;Section 72 carry forward business losses;Section 80C deduction;Section 80D medical insurance deduction;Section 80G donations;Section 80TTA savings interest;Section 87A rebate;Section 115BAC new tax regime;Section 139 return of income;Section 140A self assessment tax;Section 143 assessment;Section 148 reassessment;Section 194 TDS dividend;Section 194C TDS contractor;Section 194H TDS commission;Section 194I TDS rent;Section 194J TDS professional fees;Section 195 TDS non resident;Section 206AA PAN TDS;Section 234A interest late return;Section 234B advance tax interest;Section 234C deferment advance tax;Section 271 penalty basics;Section 276 prosecution basics",
"GST India":"GST registration threshold;GST composition scheme;GST tax invoice;GST bill of supply;GST debit note credit note;GSTR-1;GSTR-3B;GSTR-9 annual return;GSTR-9C reconciliation;GST input tax credit conditions;Blocked credits GST;GST reverse charge;GST place of supply goods;GST place of supply services;GST time of supply;GST value of supply;GST job work;GST e-invoicing;GST e-way bill;GST refunds;GST assessment;GST audit;GST inspection search seizure;GST demands and recovery;GST liability in special cases;GST TDS;GST TCS;GST export of goods;GST export of services;GST import of services;GST exempt supplies;GST nil rated supplies;GST zero rated supplies;GST rate structure;GST HSN SAC classification;GST advance ruling;GST appeals;GST offences and penalties",
"Companies Act India":"Companies Act incorporation;Private company vs public company;One person company;Section 2 company definitions;Memorandum of association;Articles of association;Section 42 private placement;Section 43 kinds of share capital;Section 47 voting rights;Section 55 preference shares;Section 62 further issue of capital;Section 68 buy back;Section 73 deposits;Section 77 charges;Section 88 register of members;Section 92 annual return;Section 96 annual general meeting;Section 100 extraordinary general meeting;Section 117 filing resolutions;Section 128 books of account;Section 129 financial statements;Section 134 board report;Section 135 CSR;Section 139 auditor appointment;Section 143 auditor powers;Section 148 cost audit;Section 149 board composition;Section 152 director appointment;Section 164 director disqualification;Section 166 director duties;Section 173 board meetings;Section 177 audit committee;Section 178 nomination remuneration committee;Section 179 board powers;Section 180 restrictions on board powers;Section 184 disclosure of interest;Section 185 loans to directors;Section 186 loans and investments;Section 188 related party transactions;Section 189 register of contracts;Section 196 managerial remuneration;Section 197 overall managerial remuneration;Section 203 key managerial personnel;Section 230 compromise and arrangement;Section 232 merger and amalgamation;Section 248 strike off;Section 271 winding up by tribunal",
"Derivatives Strategies":"Long call;Short call;Long put;Short put;Covered call;Protective put;Bull call spread;Bear put spread;Bull put spread;Bear call spread;Long straddle;Short straddle;Long strangle;Short strangle;Iron condor;Iron butterfly;Butterfly spread;Calendar spread;Diagonal spread;Collar strategy;Ratio spread;Synthetic long stock;Synthetic short stock;Box spread;Futures calendar spread;Cash and carry arbitrage;Reverse cash and carry;Delta hedging strategy;Gamma scalping basics;Vega trading basics",
"Banking Products and Regulation":"Savings account;Current account;Fixed deposit;Recurring deposit;Overdraft;Cash credit;Term loan;Working capital loan;Housing loan;Vehicle loan;Education loan;Personal loan;Credit card;Debit card;UPI payments;NEFT RTGS IMPS;SWIFT payments;Letter of credit types;Bank guarantee types;Bill discounting;Factoring;Forfaiting;Priority sector targets;CRR and SLR;Repo and reverse repo;Marginal standing facility;Bank rate;Base rate and MCLR;External benchmark lending rate;Prompt corrective action;Basel III capital;Liquidity coverage ratio;Net stable funding ratio;Stressed assets framework",
"Insurance and Actuarial Products":"Term plan riders;Whole life insurance;Money back policy;Child plan;Pension plan;Immediate annuity;Deferred annuity;Variable annuity;Health indemnity plan;Health benefit plan;Critical illness cover;Personal accident cover;Travel insurance;Home insurance;Shopkeeper insurance;Professional indemnity insurance;Directors and officers insurance;Cyber insurance;Crop insurance;Motor third party insurance;Motor own damage insurance;No claim bonus;Insurance premium calculation;Bonus in life insurance;Surrender value;Paid up value;Free look period;Insurance claim intimation;Insurance ombudsman",
"ESG Frameworks":"GRI 2 general disclosures;GRI 302 energy;GRI 305 emissions;GRI 403 occupational health safety;IFRS S1 sustainability disclosures;IFRS S2 climate disclosures;TCFD governance;TCFD strategy;TCFD risk management;TCFD metrics and targets;SASB materiality map;CDP climate questionnaire;Science based targets;Net zero commitment;Carbon credits;Renewable energy certificates;Green taxonomy;EU CSRD basics;BRSR core India;ESG assurance;Double materiality;Stakeholder engagement in ESG;Human capital disclosure;Diversity equity inclusion metrics;Anti corruption disclosure",
"Accounting Entries and Reconciliations":"Journal for credit sales;Journal for credit purchases;Journal for sales returns;Journal for purchase returns;Journal for depreciation;Journal for provision for doubtful debts;Journal for bad debts written off;Journal for salary payment;Journal for rent prepaid;Journal for income received in advance;Journal for share issue;Journal for share forfeiture;Journal for debenture issue;Journal for redemption of debentures;Journal for bonus shares;Journal for rights issue;Bank reconciliation timing differences;GST reconciliation GSTR 2B vs books;TDS reconciliation 26AS vs books;Vendor reconciliation;Customer reconciliation;Inventory reconciliation;Fixed asset register reconciliation;Payroll reconciliation;Intercompany reconciliation;Suspense account clearing",
}
added=0
for subject,items in EXTRA.items():
    for i,t in enumerate(items.split(';'),1):
        if t.lower() in seen: continue
        seen.add(t.lower()); added+=1
        topics.append(dict(topic_id=slug(t),topic=t,subject=subject,
            difficulty='Foundation' if i<=10 else 'Intermediate' if i<=25 else 'Advanced',
            learn_search_url='https://www.google.com/search?q='+quote_plus(t+' explained'),
            video_search_url='https://www.youtube.com/results?search_query='+quote_plus(t+' lecture'),
            practice_search_url='https://www.google.com/search?q='+quote_plus(t+' practice questions')))
write('topics.csv',topics)
print('added topics',added,'total unique topics',len(topics))

FEATURES=[
(1,"Overview","Dashboard counters for courses categories topics links"),
(2,"Overview","Chart by category"),
(3,"Overview","Chart by jurisdiction"),
(4,"Overview","Chart by level and cost band"),
(5,"Overview","Featured courses"),
(6,"Overview","Recently viewed courses"),
(7,"Course Finder","Guided step by step course finder"),
(8,"Explore","100 course catalogue"),
(9,"Explore","Short name search CA CPA ACCA CFA"),
(10,"Explore","Full text search in description subjects roles skills"),
(11,"Explore","Category filter"),
(12,"Explore","Jurisdiction filter"),
(13,"Explore","Awarding body filter"),
(14,"Explore","Level filter"),
(15,"Explore","Education level filter"),
(16,"Explore","Cost band filter"),
(17,"Explore","Target role filter"),
(18,"Explore","Maths requirement filter"),
(19,"Explore","Grid card view"),
(20,"Explore","List table view"),
(21,"Explore","Course profile tabs overview subjects careers links"),
(22,"Explore","Add to compare from catalogue and profile"),
(23,"Explore","Add to shortlist from catalogue and profile"),
(24,"Compare","Compare 2 to 6 courses"),
(25,"Compare","40 plus comparison factors table"),
(26,"Compare","Radar chart for accounting finance audit tax law maths data communication"),
(27,"Compare","Bar chart difficulty India relevance global mobility"),
(28,"Compare","Comparison CSV download"),
(29,"Compare","Comparison Excel download"),
(30,"Eligibility","Eligibility checker by education and experience"),
(31,"Eligibility","Exemptions guidance with official search links"),
(32,"Eligibility","Registration checklist generator"),
(33,"Eligibility","Checklist download"),
(34,"Recommendation","Recommendation presets"),
(35,"Recommendation","Adjustable weights"),
(36,"Recommendation","Ranked recommendations with reasons"),
(37,"Recommendation","Budget sensitivity check"),
(38,"Careers","24 career roles table"),
(39,"Careers","Role jobs and salary search links"),
(40,"Careers","Skills gap selector"),
(41,"Careers","Skills gap table and radar chart"),
(42,"Fees","Fee component calculator with user entered fees"),
(43,"Fees","Retake and extra year scenario"),
(44,"Fees","Monthly saving planner"),
(45,"Fees","Currency conversion at user rate"),
(46,"Fees","Fee plan CSV download"),
(47,"Syllabus","Subject map for 100 courses"),
(48,"Syllabus","Topic search"),
(49,"Syllabus","Topic subject and difficulty filters"),
(50,"Syllabus","Topic learn video and practice links"),
(51,"Syllabus","Subject coverage comparison for selected courses"),
(52,"Study Planner","Study hours allocation by subject"),
(53,"Study Planner","Study plan CSV download"),
(54,"Study Planner","Calendar ICS download"),
(55,"Study Planner","Saved plan in workspace export"),
(56,"Exams and Jobs","Exam dates search links per course"),
(57,"Exams and Jobs","Pass rate search links per course"),
(58,"Exams and Jobs","Salary and jobs search links per course"),
(59,"Exams and Jobs","User verified exam pass rate salary entry"),
(60,"Exams and Jobs","Own exam calendar entries with ICS download"),
(61,"Articles and Search","Articles and guides links per course"),
(62,"Articles and Search","Google News YouTube official syllabus fees eligibility search hub"),
(63,"Workspace","Saved shortlist add and remove"),
(64,"Workspace","Saved comparisons"),
(65,"Workspace","Workspace export JSON"),
(66,"Workspace","Workspace import JSON"),
(67,"Data","Data editor for courses table"),
(68,"Data","Upload CSV to replace catalogue in session"),
(69,"Data","Download editable Excel CSV and JSON data"),
(70,"Data","Feature audit data dictionary and validation report"),
]
rows=[dict(feature_no=n,group=g,feature=f,status="In revised zip",note="Implemented in app screen or bundled data file. Verify official fees dates and pass rates before deciding.") for n,g,f in FEATURES]
rows += [
dict(feature_no=71,group="Honest limits",feature="6000 unique topics",status="Not padded",note=f"Bundled topic bank has {len(topics)} unique curated topics plus 1000 course subject rows and 1200 article search links. Add topics in Excel instead of dummy repeats."),
dict(feature_no=72,group="Honest limits",feature="Bundled exact fees exam dates pass rates salaries",status="Not fabricated",note="Search links and user verified entry are provided. Exact values change by body country attempt and employer."),
dict(feature_no=73,group="Honest limits",feature="User login and permanent public workspace",status="Not included",note="Needs authentication and managed database. Workspace export import JSON is provided."),
dict(feature_no=74,group="Honest limits",feature="Live scraping and browser automation",status="Not included",note="Clickable official Google News and YouTube search links are provided instead."),
dict(feature_no=75,group="Deployment",feature="Light dark theme animated CSS responsive layout",status="In revised zip",note="Sidebar theme toggle and assets/styles.css"),
dict(feature_no=76,group="Deployment",feature="Tests GitHub Actions Docker Render Procfile launchers",status="In revised zip",note="tests folder workflow Dockerfile render.yaml Procfile run scripts"),
]
write('feature_audit.csv',rows)
print('feature audit rows',len(rows),'implemented numbered',len(FEATURES))


# Rebuild editable Excel workbook so sheets match updated CSV files
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter
wb=Workbook(); wb.remove(wb.active)
for title,name in [('Courses_100','courses.csv'),('Subjects_Map','subjects.csv'),('Topics','topics.csv'),('Articles_Search','articles_search.csv'),('Roles','roles.csv'),('Feature_Audit','feature_audit.csv'),('Data_Dictionary','data_dictionary.csv')]:
    rows=read(name); ws=wb.create_sheet(title)
    fields=list(rows[0].keys()); ws.append(fields)
    for r in rows: ws.append([r.get(f,'') for f in fields])
    fill=PatternFill('solid',fgColor='1F4E79'); font=Font(color='FFFFFF',bold=True)
    for cell in ws[1]:
        cell.fill=fill; cell.font=font; cell.alignment=Alignment(wrap_text=True,vertical='center')
    ws.freeze_panes='A2'; ws.auto_filter.ref=ws.dimensions
    for i,f in enumerate(fields,1):
        ws.column_dimensions[get_column_letter(i)].width=min(42,max(14,len(f)+4))
wb.save(BASE/'Nexus_Data_Editable.xlsx')
print('Excel workbook rebuilt')
