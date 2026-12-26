import csv, json, re
from pathlib import Path
from urllib.parse import quote_plus

BASE = Path(__file__).resolve().parents[1]
DATA = BASE / 'data'
DATA.mkdir(parents=True, exist_ok=True)

# name, short, body, jurisdiction, level, min_education, official_url, structure
GROUPS = {
"Accounting & Reporting": [
("Chartered Accountant India","CA India","ICAI","India","Professional","School or Graduate routes","https://www.icai.org","Foundation, Intermediate, Final and practical training"),
("Association of Chartered Certified Accountants","ACCA","ACCA","UK / Global","Professional","School or Graduate routes","https://www.accaglobal.com","Applied Knowledge, Applied Skills, Strategic Professional and practical experience"),
("Certified Public Accountant USA","US CPA","AICPA and State Boards","USA","Professional","Graduate","https://www.aicpa-cima.com","Core and discipline exam sections plus state licensing requirements"),
("Chartered Accountant ICAEW","ICAEW ACA","ICAEW","UK","Professional","School or Graduate routes","https://www.icaew.com","Certificate, Professional and Advanced levels plus practical work experience"),
("Certified Practising Accountant Australia","CPA Australia","CPA Australia","Australia","Professional","Graduate","https://www.cpaaustralia.com.au","Foundation or degree entry, CPA Program subjects and practical experience"),
("Chartered Professional Accountant Canada","CPA Canada","CPA Canada","Canada","Professional","Graduate","https://www.cpacanada.ca","Preparatory courses if needed, Professional Education Program and practical experience"),
("Chartered Accountant Australia and New Zealand","CA ANZ","Chartered Accountants ANZ","Australia / New Zealand","Professional","Graduate","https://www.charteredaccountantsanz.com","CA Program subjects, workshops and practical experience"),
("Chartered Accountant South Africa","CA(SA)","SAICA","South Africa","Professional","Graduate","https://www.saica.org.za","Academic programme, training contract and professional examinations"),
("HKICPA Qualification Programme","HKICPA QP","HKICPA","Hong Kong","Professional","Graduate","https://www.hkicpa.org.hk","Associate and Professional levels, workshops and practical experience"),
("Singapore Chartered Accountant Qualification","Singapore CA","ISCA","Singapore","Professional","Graduate","https://isca.org.sg","Foundation or Professional programme and practical experience"),
("Malaysian Institute of Certified Public Accountants","MICPA","MICPA","Malaysia","Professional","Graduate","https://www.micpa.com.my","Professional examinations and practical experience"),
("Chartered Accountant Ireland","CA Ireland","Chartered Accountants Ireland","Ireland","Professional","School or Graduate routes","https://www.charteredaccountants.ie","CAP, FAE examinations and training contract"),
("Chartered Accountant ICAS","ICAS CA","ICAS","Scotland / UK","Professional","School or Graduate routes","https://www.icas.com","Test of Competence, Test of Professional Skills, Test of Professional Expertise and practical experience"),
("AAT Level 4 Professional Diploma in Accounting","AAT Level 4","AAT","UK","Intermediate","School","https://www.aat.org.uk","Level 4 units and assessments"),
("ACCA Foundation in Accountancy","ACCA FIA","ACCA","Global","Foundation","School","https://www.accaglobal.com","Foundation-level awards and diplomas"),
("ACCA Diploma in International Financial Reporting","DipIFR","ACCA","Global","Specialist","Graduate or Professional","https://www.accaglobal.com","IFRS-focused diploma examination"),
],
"Management Accounting & FP&A": [
("Cost and Management Accountant India","CMA India","ICMAI","India","Professional","School or Graduate routes","https://icmai.in","Foundation, Intermediate, Final and practical training"),
("Certified Management Accountant USA","US CMA","IMA","USA / Global","Professional","Graduate","https://www.imanet.org","Two exam parts and experience requirement"),
("CIMA Professional Qualification CGMA","CIMA CGMA","CIMA and AICPA","UK / Global","Professional","School or Graduate routes","https://www.cimaglobal.com","Operational, Management and Strategic levels plus practical experience"),
("Certified Management Accountant Australia","CMA Australia","Institute of Certified Management Accountants Australia","Australia","Professional","Graduate","https://cmawebline.org","Management accounting subjects and professional requirements"),
("Financial Modeling and Valuation Analyst","FMVA","Corporate Finance Institute","Global","Specialist","Any","https://corporatefinanceinstitute.com","Online financial modelling and valuation courses and assessments"),
("Financial Planning and Analysis Certificate","FPAC","Association for Financial Professionals","USA / Global","Specialist","Graduate or Professional","https://www.afponline.org","FP&A exam and professional requirements"),
("Advanced Financial Modeler","AFM","Financial Modeling Institute","Global","Specialist","Any","https://fminstitute.com","Financial modelling examination"),
("Certified Cost Professional","CCP","AACE International","Global","Specialist","Graduate or Professional","https://web.aacei.org","Cost engineering examination and experience requirements"),
("CIMA Diploma in Management Accounting","CIMA Dip MA","CIMA","UK / Global","Intermediate","School or Graduate routes","https://www.cimaglobal.com","Operational level of CIMA qualification"),
],
"Audit, Risk & Governance": [
("Company Secretary India","CS India","ICSI","India","Professional","School or Graduate routes","https://www.icsi.edu","Executive, Professional and practical training"),
("Certified Internal Auditor","CIA","The Institute of Internal Auditors","Global","Professional","Graduate","https://www.theiia.org","Three exam parts and experience requirement"),
("Certified Information Systems Auditor","CISA","ISACA","Global","Specialist","Graduate or Professional","https://www.isaca.org","Exam and information systems audit experience"),
("Certified in Risk and Information Systems Control","CRISC","ISACA","Global","Specialist","Graduate or Professional","https://www.isaca.org","Exam and risk and control experience"),
("Certified Information Security Manager","CISM","ISACA","Global","Specialist","Graduate or Professional","https://www.isaca.org","Exam and information security management experience"),
("Certified Fraud Examiner","CFE","Association of Certified Fraud Examiners","Global","Specialist","Graduate or Professional","https://www.acfe.com","Four exam sections and professional requirements"),
("Certified Anti-Money Laundering Specialist","CAMS","ACAMS","Global","Specialist","Any","https://www.acams.org","AML examination and eligibility credits"),
("ISO 9001 Lead Auditor","ISO 9001 LA","CQI and IRCA approved providers","Global","Specialist","Professional","https://www.quality.org","Quality management systems lead auditor training and assessment"),
("ISO 27001 Lead Auditor","ISO 27001 LA","CQI and IRCA approved providers","Global","Specialist","Professional","https://www.quality.org","Information security management systems lead auditor training and assessment"),
("Certified Compliance and Ethics Professional","CCEP","Compliance Certification Board","Global","Specialist","Professional","https://www.corporatecompliance.org","Compliance and ethics examination"),
("Professional Risk Manager","PRM","PRMIA","Global","Specialist","Graduate or Professional","https://prmia.org","Risk management examinations"),
("Sustainability and Climate Risk Certificate","SCR","GARP","Global","Specialist","Any","https://www.garp.org","Climate and sustainability risk examination"),
],
"Taxation": [
("Enrolled Agent","EA","Internal Revenue Service","USA","Professional","Any","https://www.irs.gov","Special Enrollment Examination and tax compliance requirements"),
("Advanced Diploma in International Taxation","ADIT","Chartered Institute of Taxation","UK / Global","Specialist","Graduate or Professional","https://www.tax.org.uk","International tax papers"),
("Chartered Tax Adviser UK","CTA UK","Chartered Institute of Taxation","UK","Professional","Graduate or Professional","https://www.tax.org.uk","Tax papers and professional requirements"),
("GST Practitioner India","GST Practitioner","NACIN and GST authorities","India","Specialist","Graduate","https://www.gst.gov.in","GST practitioner enrolment and examination requirements as notified"),
("Certificate in Transfer Pricing","Transfer Pricing Certificate","Chartered Institute of Taxation","UK / Global","Specialist","Graduate or Professional","https://www.tax.org.uk","Transfer pricing papers"),
("Postgraduate Diploma in Taxation India","PG Diploma Taxation","Indian universities and institutes","India","Intermediate","Graduate","https://www.ugc.gov.in","University diploma in direct and indirect taxation"),
("IRS Annual Filing Season Program Record of Completion","IRS AFSP","Internal Revenue Service","USA","Foundation","Any","https://www.irs.gov","Annual refresher course and continuing education"),
],
"Investment & Markets": [
("Chartered Financial Analyst","CFA","CFA Institute","Global","Professional","Graduate","https://www.cfainstitute.org","Three exam levels and work experience"),
("Financial Risk Manager","FRM","GARP","Global","Professional","Any","https://www.garp.org","Two exam parts and work experience"),
("Chartered Alternative Investment Analyst","CAIA","CAIA Association","Global","Specialist","Any","https://caia.org","Two exam levels"),
("Certificate in Investment Performance Measurement","CIPM","CFA Institute","Global","Specialist","Any","https://www.cfainstitute.org","Two exam levels and experience"),
("Chartered Market Technician","CMT","CMT Association","Global","Specialist","Any","https://cmtassociation.org","Three exam levels"),
("Certificate in Quantitative Finance","CQF","CQF Institute","Global","Specialist","Graduate","https://www.cqf.com","Quantitative finance programme and assessments"),
("Energy Risk Professional","ERP","GARP","Global","Specialist","Any","https://www.garp.org","Energy risk examination"),
("Financial Data Professional","FDP","CAIA Association and FDP Institute","Global","Specialist","Any","https://fdpinstitute.org","Data science for finance programme and examination"),
("CFA Certificate in ESG Investing","ESG Investing Certificate","CFA Institute","Global","Specialist","Any","https://www.cfainstitute.org","ESG investing examination"),
("CFA Investment Foundations Certificate","Investment Foundations","CFA Institute","Global","Foundation","Any","https://www.cfainstitute.org","Investment industry foundations examination"),
("NISM Series XV Research Analyst","NISM Research Analyst","National Institute of Securities Markets","India","Specialist","Graduate","https://www.nism.ac.in","Research analyst certification examination"),
("NISM Series VIII Equity Derivatives","NISM Equity Derivatives","National Institute of Securities Markets","India","Specialist","Any","https://www.nism.ac.in","Equity derivatives certification examination"),
("NISM Series V-A Mutual Fund Distributors","NISM Mutual Fund Distributors","National Institute of Securities Markets","India","Foundation","Any","https://www.nism.ac.in","Mutual fund distributors certification examination"),
("NISM Series X-A Investment Adviser Level 1","NISM Investment Adviser L1","National Institute of Securities Markets","India","Specialist","Graduate","https://www.nism.ac.in","Investment adviser level 1 examination"),
("NISM Series VII Securities Operations and Risk Management","NISM SORM","National Institute of Securities Markets","India","Specialist","Any","https://www.nism.ac.in","Securities operations and risk management examination"),
],
"Banking, Credit & Treasury": [
("Junior Associate of Indian Institute of Bankers","JAIIB","Indian Institute of Banking and Finance","India","Intermediate","Professional","https://www.iibf.org.in","Banking papers for bank employees"),
("Certified Associate of Indian Institute of Bankers","CAIIB","Indian Institute of Banking and Finance","India","Specialist","Professional","https://www.iibf.org.in","Advanced banking papers after JAIIB"),
("Diploma in Banking and Finance","DBF IIBF","Indian Institute of Banking and Finance","India","Intermediate","Graduate","https://www.iibf.org.in","Banking and finance diploma papers"),
("Certified Treasury Professional","CTP","Association for Financial Professionals","USA / Global","Specialist","Professional","https://www.afponline.org","Treasury management examination"),
("ACT Diploma in Treasury Management","ACT DipTM","Association of Corporate Treasurers","UK / Global","Specialist","Graduate or Professional","https://www.treasurers.org","Treasury management diploma units"),
("ACT Certificate in Treasury Fundamentals","ACT CertTF","Association of Corporate Treasurers","UK / Global","Foundation","Any","https://www.treasurers.org","Treasury fundamentals certificate"),
("Certified Lending Business Banker","CLBB","American Bankers Association","USA","Specialist","Professional","https://www.aba.com","Commercial lending examination and experience"),
("Credit Risk Certification","CRC RMA","Risk Management Association","USA / Global","Specialist","Professional","https://www.rmahq.org","Credit risk examination"),
],
"Financial Planning, Wealth & Insurance": [
("Certified Financial Planner","CFP","CFP Board and FPSB network","Global","Professional","Graduate","https://www.cfp.net","Education, examination, experience and ethics"),
("Chartered Financial Consultant","ChFC","The American College of Financial Services","USA","Specialist","Professional","https://www.theamericancollege.edu","Financial planning courses"),
("Chartered Life Underwriter","CLU","The American College of Financial Services","USA","Specialist","Professional","https://www.theamericancollege.edu","Life insurance and estate planning courses"),
("Retirement Income Certified Professional","RICP","The American College of Financial Services","USA","Specialist","Professional","https://www.theamericancollege.edu","Retirement income planning courses"),
("Wealth Management Certified Professional","WMCP","The American College of Financial Services","USA","Specialist","Professional","https://www.theamericancollege.edu","Wealth management courses"),
("Certified Private Wealth Advisor","CPWA","Investments and Wealth Institute","USA / Global","Specialist","Professional","https://investmentsandwealth.org","Private wealth programme and examination"),
("Certified Investment Management Analyst","CIMA Investment Analyst","Investments and Wealth Institute","USA / Global","Specialist","Professional","https://investmentsandwealth.org","Investment management programme and examination"),
("Chartered Property Casualty Underwriter","CPCU","The Institutes","USA","Specialist","Professional","https://www.theinstitutes.org","Property and casualty insurance courses and examinations"),
("Chartered Insurance Institute Advanced Diploma ACII","ACII","Chartered Insurance Institute","UK / Global","Professional","Professional","https://www.cii.co.uk","Advanced insurance units"),
("Fellow Life Management Institute","FLMI","LOMA","Global","Specialist","Professional","https://www.loma.org","Life insurance and financial services courses"),
],
"Actuarial & Insurance Science": [
("Associate of the Society of Actuaries","ASA","Society of Actuaries","USA / Global","Professional","Graduate","https://www.soa.org","Actuarial examinations, modules and professionalism course"),
("Fellow of the Society of Actuaries","FSA","Society of Actuaries","USA / Global","Professional","Graduate","https://www.soa.org","ASA plus fellowship track requirements"),
("Fellow of the Institute and Faculty of Actuaries","FIA IFoA","Institute and Faculty of Actuaries","UK / Global","Professional","Graduate","https://actuaries.org.uk","Core, specialist and advanced actuarial examinations plus work experience"),
("Chartered Enterprise Risk Actuary","CERA","International Actuarial Association member bodies","Global","Specialist","Graduate or Professional","https://www.actuaries.org","Enterprise risk management actuarial requirements"),
("Associate Member Institute of Actuaries of India","Associate IAI","Institute of Actuaries of India","India","Professional","School or Graduate routes","https://www.actuariesindia.org","Actuarial examinations and membership requirements"),
],
"Valuation, Insolvency & Corporate": [
("Certified Valuation Analyst","CVA","NACVA","USA / Global","Specialist","Graduate or Professional","https://www.nacva.com","Business valuation training and examination"),
("Accredited in Business Valuation","ABV","AICPA","USA","Specialist","Professional","https://www.aicpa-cima.com","Business valuation credential requirements"),
("Registered Valuer India","Registered Valuer","Insolvency and Bankruptcy Board of India","India","Specialist","Graduate or Professional","https://ibbi.gov.in","Valuation course and examination by asset class"),
("Insolvency Professional India","Insolvency Professional","Insolvency and Bankruptcy Board of India","India","Specialist","Graduate or Professional","https://ibbi.gov.in","Limited Insolvency Examination and registration requirements"),
("Certified Business Analysis Professional","CBAP","IIBA","Global","Specialist","Professional","https://www.iiba.org","Business analysis examination and experience"),
("Fundamentals of Sustainability Accounting Credential","SASB FSA Credential","IFRS Foundation","Global","Specialist","Any","https://sasb.ifrs.org","Sustainability accounting examinations"),
],
"Finance Technology & Data": [
("Microsoft Power BI Data Analyst PL-300","Power BI PL-300","Microsoft","Global","Specialist","Any","https://learn.microsoft.com","Power BI data analyst examination"),
("Microsoft Office Specialist Excel Expert","Excel Expert","Microsoft","Global","Intermediate","Any","https://learn.microsoft.com","Excel expert examination"),
("Tableau Desktop Specialist","Tableau Specialist","Tableau and Salesforce","Global","Foundation","Any","https://www.tableau.com","Tableau desktop specialist examination"),
("Alteryx Designer Core Certification","Alteryx Core","Alteryx","Global","Foundation","Any","https://www.alteryx.com","Alteryx Designer core examination"),
("Google Data Analytics Certificate","Google Data Analytics","Google","Global","Foundation","Any","https://grow.google","Online data analytics certificate programme"),
("SAP Certified Associate Financial Accounting","SAP FI Certification","SAP","Global","Specialist","Professional","https://www.sap.com","SAP financial accounting certification examination"),
("Oracle Financials Cloud Certification","Oracle Financials Cloud","Oracle","Global","Specialist","Professional","https://www.oracle.com","Oracle financials cloud certification examination"),
("QuickBooks Certified ProAdvisor","QuickBooks ProAdvisor","Intuit","Global","Specialist","Any","https://quickbooks.intuit.com","QuickBooks ProAdvisor training and assessment"),
("TallyPrime Certification","TallyPrime","Tally Solutions","India","Foundation","Any","https://tallysolutions.com","TallyPrime accounting software training and assessment"),
("Certified Analytics Professional","CAP Analytics","INFORMS","Global","Specialist","Graduate or Professional","https://www.informs.org","Analytics examination and experience"),
("Xero Advisor Certification","Xero Advisor","Xero","Global","Foundation","Any","https://www.xero.com","Xero advisor training and assessment"),
("Microsoft Dynamics 365 Finance Functional Consultant MB-310","Dynamics 365 Finance MB-310","Microsoft","Global","Specialist","Professional","https://learn.microsoft.com","Dynamics 365 finance examination"),
],
}

CATEGORY = {
"Accounting & Reporting": dict(
 subjects="Financial Accounting;Financial Reporting;Management Accounting;Auditing and Assurance;Taxation;Corporate Law;Business Economics;Financial Management;Accounting Standards;Ethics and Professional Skills",
 roles="Accountant;Audit Associate;Financial Reporting Analyst;Finance Manager;Controller;Chief Financial Officer",
 skills="Accounting;Reporting;Excel;Reconciliation;Audit evidence;Tax basics;Communication",
 scores=dict(accounting=5,finance=3,audit=4,tax=3,law=3,maths=3,data=3,communication=4), difficulty=4),
"Management Accounting & FP&A": dict(
 subjects="Cost Accounting;Management Accounting;Budgeting and Forecasting;Financial Planning and Analysis;Performance Management;Financial Modelling;Corporate Finance;Business Strategy;Data Analytics;Decision Making",
 roles="Cost Accountant;FP&A Analyst;Management Accountant;Finance Business Partner;Plant Controller;Finance Manager",
 skills="Costing;Budgeting;Forecasting;Excel modelling;Variance analysis;Business partnering;Presentation",
 scores=dict(accounting=4,finance=4,audit=2,tax=2,law=2,maths=4,data=4,communication=4), difficulty=4),
"Audit, Risk & Governance": dict(
 subjects="Internal Audit;External Audit;Risk Management;Internal Controls;Governance;Fraud Examination;Information Systems Audit;Compliance;Ethics;Report Writing",
 roles="Internal Auditor;Risk Analyst;Compliance Officer;Fraud Examiner;IT Auditor;Governance Manager",
 skills="Controls testing;Risk assessment;Investigation;Documentation;Interviewing;Data analytics;Report writing",
 scores=dict(accounting=3,finance=3,audit=5,tax=1,law=4,maths=3,data=4,communication=4), difficulty=4),
"Taxation": dict(
 subjects="Direct Tax;Indirect Tax;International Tax;Transfer Pricing;Tax Planning;Tax Compliance;GST and VAT;Corporate Tax;Personal Tax;Tax Litigation Basics",
 roles="Tax Associate;Tax Consultant;GST Consultant;International Tax Analyst;Transfer Pricing Analyst;Tax Manager",
 skills="Tax law reading;Return preparation;Research;Documentation;Excel;Client communication;Deadline management",
 scores=dict(accounting=3,finance=2,audit=2,tax=5,law=5,maths=3,data=3,communication=4), difficulty=4),
"Investment & Markets": dict(
 subjects="Equity Valuation;Fixed Income;Derivatives;Portfolio Management;Financial Statement Analysis;Economics;Quantitative Methods;Alternative Investments;Risk Management;Ethics in Markets",
 roles="Equity Research Analyst;Portfolio Analyst;Risk Analyst;Investment Adviser;Trader Support Analyst;Fund Accountant",
 skills="Valuation;Financial modelling;Market research;Statistics;Excel;Python basics;Investment writing",
 scores=dict(accounting=3,finance=5,audit=1,tax=1,law=2,maths=5,data=4,communication=4), difficulty=5),
"Banking, Credit & Treasury": dict(
 subjects="Banking Operations;Credit Analysis;Treasury Management;Risk Management in Banks;Financial Markets;Working Capital;Trade Finance;Regulatory Compliance;Accounting for Banks;Customer Relationship",
 roles="Bank Officer;Credit Analyst;Treasury Analyst;Relationship Manager;Risk Officer;Operations Manager",
 skills="Credit appraisal;Financial statement analysis;Treasury operations;Compliance;Excel;Customer service;Risk assessment",
 scores=dict(accounting=3,finance=4,audit=2,tax=1,law=3,maths=4,data=3,communication=4), difficulty=3),
"Financial Planning, Wealth & Insurance": dict(
 subjects="Personal Financial Planning;Retirement Planning;Insurance Planning;Tax Planning for Individuals;Estate Planning;Investment Planning;Risk Profiling;Behavioural Finance;Ethics and Regulation;Client Communication",
 roles="Financial Planner;Wealth Adviser;Insurance Adviser;Retirement Planner;Relationship Manager;Paraplanner",
 skills="Goal planning;Insurance analysis;Investment basics;Tax basics;Client communication;CRM;Presentation",
 scores=dict(accounting=2,finance=4,audit=1,tax=3,law=3,maths=3,data=2,communication=5), difficulty=3),
"Actuarial & Insurance Science": dict(
 subjects="Probability;Statistics;Financial Mathematics;Life Insurance Mathematics;General Insurance;Pensions;Risk Modelling;Economics;Data Science for Actuaries;Professionalism",
 roles="Actuarial Analyst;Pricing Analyst;Reserving Analyst;Risk Modeller;Pensions Analyst;Insurance Data Analyst",
 skills="Probability;Statistics;Excel;R or Python;Modelling;Report writing;Problem solving",
 scores=dict(accounting=2,finance=4,audit=1,tax=1,law=2,maths=5,data=5,communication=3), difficulty=5),
"Valuation, Insolvency & Corporate": dict(
 subjects="Business Valuation;Corporate Law;Insolvency Law;Financial Statement Analysis;Mergers and Acquisitions;Due Diligence;Sustainability Reporting;Business Analysis;Negotiation;Professional Ethics",
 roles="Valuation Analyst;Insolvency Associate;Corporate Finance Analyst;Business Analyst;ESG Analyst;Transaction Services Associate",
 skills="Valuation;Due diligence;Legal reading;Financial modelling;Report writing;Negotiation;Research",
 scores=dict(accounting=4,finance=4,audit=2,tax=2,law=5,maths=4,data=3,communication=4), difficulty=4),
"Finance Technology & Data": dict(
 subjects="Excel for Finance;Power BI and Dashboards;Accounting Software;ERP Finance;Data Cleaning;SQL Basics;Python for Finance;Automation;Data Visualisation;Finance Process Controls",
 roles="Finance Data Analyst;MIS Executive;ERP Finance Consultant;Accounting Software Specialist;Business Intelligence Analyst;Automation Analyst",
 skills="Excel;Power BI;SQL;Data cleaning;Dashboard design;ERP processes;Automation",
 scores=dict(accounting=3,finance=3,audit=2,tax=1,law=1,maths=3,data=5,communication=3), difficulty=3),
}

def slug(s):
    return re.sub(r'[^a-z0-9]+','-',s.lower()).strip('-')

def cost_band(level, jurisdiction, category):
    india = 'India' in jurisdiction
    if level == 'Foundation':
        return 'Low' if india else 'Low to Medium'
    if level == 'Intermediate':
        return 'Low to Medium' if india else 'Medium'
    if level == 'Specialist':
        return 'Medium' if india else 'Medium to High'
    return 'Medium' if india else 'High to Very High'

def duration(level):
    return {
        'Foundation':'About 3 to 12 months, depending on pace',
        'Intermediate':'About 6 months to 2 years, depending on pace',
        'Specialist':'About 3 months to 2 years, depending on pace and experience rules',
        'Professional':'About 2 to 5 years, depending on exemptions, attempts and training',
    }[level]

def study_hours(level):
    return {'Foundation':'100 to 400 hours indicative','Intermediate':'300 to 900 hours indicative','Specialist':'100 to 800 hours indicative','Professional':'1200 to 3500 hours indicative'}[level]

courses=[]
for category, items in GROUPS.items():
    meta=CATEGORY[category]
    for name,short,body,jurisdiction,level,education,url,structure in items:
        india = 5 if jurisdiction=='India' else 4 if 'India' in jurisdiction else 3 if jurisdiction=='Global' else 2
        global_mob = 5 if jurisdiction in ('Global','UK / Global','USA / Global') else 4 if '/' in jurisdiction else 3 if jurisdiction in ('UK','USA','Australia','Canada') else 2
        diff = meta['difficulty'] + (1 if level=='Professional' and meta['difficulty']<5 else 0) - (1 if level=='Foundation' else 0)
        diff=max(1,min(5,diff))
        desc=(f"{name} ({short}) is a {level.lower()} route in {category.lower()}, awarded or recognised by {body} for {jurisdiction}. "
              f"Core study areas include {', '.join(meta['subjects'].split(';')[:5]).lower()}. "
              f"It is commonly relevant to roles such as {', '.join(meta['roles'].split(';')[:3]).lower()}. "
              f"Structure: {structure}. Fees, dates, pass rates and exact eligibility change, so use the official link and search links in this app before deciding.")
        row=dict(
            id=slug(short), name=name, short_name=short, category=category, awarding_body=body,
            jurisdiction=jurisdiction, level=level, min_education=education, official_url=url,
            structure=structure, description=desc, subjects=meta['subjects'], target_roles=meta['roles'],
            key_skills=meta['skills'], duration_estimate=duration(level), study_hours_estimate=study_hours(level),
            cost_band=cost_band(level,jurisdiction,category),
            cost_note='Relative band only, not a fee quote. Add registration, exam, membership, tuition, material, travel and retake costs in Fees page.',
            exam_frequency='Multiple windows or annual cycles depending on body. Verify current calendar.',
            exam_format='Computer based, written, coursework or mixed depending on body and paper. Verify current format.',
            work_experience='Required or commonly required. Verify exact months and role rules.' if level in ('Professional','Specialist') else 'Not usually required for entry. Verify membership rules.',
            practical_training='May be required for membership or licence. Verify with body.' if level=='Professional' else 'Usually not a separate training contract. Verify membership rules.',
            exemptions='Possible for prior qualifications or subjects in some routes. Verify exemption policy and fees.',
            recognition='Recognised by employers in its home market and related finance roles. Recognition outside home jurisdiction varies.',
            india_relevance_1_5=india, global_mobility_1_5=global_mob, difficulty_1_5=diff,
            demand_note='Demand varies by city, employer type and experience. Use Jobs and Salary search links for current evidence.',
            salary_note='No salary figure is bundled. Use Salary search links and enter verified figures in Exams, Pass Rates and Jobs page.',
            pass_rate_note='No pass rate is bundled. Use Pass rate search link and official result notices.',
            exam_date_note='No exam date is bundled. Use Exam dates search link and official calendar.',
            study_mode='Self study, online, classroom or employer supported depending on provider',
            language='Mainly English for most routes. Verify paper language and centre rules.',
            maths_requirement='High' if meta['scores']['maths']>=5 else 'Medium' if meta['scores']['maths']>=3 else 'Low to Medium',
            best_for='Students and professionals targeting '+', '.join(meta['roles'].split(';')[:2]).lower(),
            not_ideal_if='You need a guaranteed job, exact fee or exact date without checking the official body, or you dislike '+('heavy maths and statistics.' if meta['scores']['maths']>=5 else 'regular study and examinations.'),
            next_step='Open official site, confirm eligibility and exemptions, then compare cost, duration and subjects with 2 to 3 alternatives.',
            data_status='Bundled descriptive data. Verify official facts before admission or payment.',
            last_reviewed='2026-12-26',
        )
        for k,v in meta['scores'].items():
            row[f'{k}_intensity_1_5']=v
        courses.append(row)

assert len(courses)==100, len(courses)
assert len({c['id'] for c in courses})==100
assert len({c['name'] for c in courses})==100

def write_csv(path, rows):
    fields=[]
    for r in rows:
        for k in r:
            if k not in fields: fields.append(k)
    with open(path,'w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=fields); w.writeheader(); w.writerows(rows)
    return fields

course_fields=write_csv(DATA/'courses.csv', courses)
(DATA/'courses.json').write_text(json.dumps(courses,indent=2,ensure_ascii=False),encoding='utf-8')

# Subjects mapping
subject_rows=[]
for c in courses:
    subs=c['subjects'].split(';')
    for i,s in enumerate(subs,1):
        subject_rows.append(dict(course_id=c['id'],course=c['short_name'],category=c['category'],subject_order=i,subject=s,
            indicative_weight='Core' if i<=5 else 'Supporting',
            search_url='https://www.google.com/search?q='+quote_plus(f"{c['short_name']} {s} syllabus topics")))
write_csv(DATA/'subjects.csv', subject_rows)

# Topic bank: curated subject -> topics (semicolon separated)
TOPIC_BANK = {
"Financial Accounting":"Accounting equation;Journal entries;Ledger and trial balance;Cash book;Bank reconciliation;Rectification of errors;Depreciation methods;Provisions and reserves;Inventory valuation;Receivables and payables;Partnership accounts;Company share capital;Debentures;Final accounts of sole proprietor;Cash flow statement basics;Ratio analysis basics;Accounting policies;Accrual and cash basis;Capital and revenue expenditure;Bills of exchange",
"Financial Reporting":"Conceptual framework;Presentation of financial statements;Revenue recognition;Leases;Financial instruments;Fair value measurement;Impairment of assets;Inventories;Property plant and equipment;Intangible assets;Provisions and contingencies;Income taxes in financial statements;Employee benefits;Share based payment;Business combinations;Consolidated financial statements;Joint arrangements;Associates and joint ventures;Foreign currency translation;Segment reporting;Earnings per share;Related party disclosures;Events after reporting period;First time adoption of IFRS",
"Management Accounting":"Cost classification;Material cost control;Labour cost control;Overhead absorption;Activity based costing;Job costing;Process costing;Marginal costing;Break even analysis;Standard costing;Variance analysis;Budgetary control;Flexible budgets;Capital budgeting;Relevant costing;Pricing decisions;Transfer pricing in management accounting;Responsibility accounting;Performance measurement;Balanced scorecard",
"Cost Accounting":"Cost sheet;Cost centres;Cost units;EOQ and inventory control;Stores ledger;Wage payment systems;Incentive schemes;Machine hour rate;Under and over absorption;Joint products and by products;Equivalent production;Process losses;Service costing;Contract costing;Batch costing;Operating costing;Uniform costing;Cost audit basics;Marginal cost equation;Contribution analysis",
"Auditing and Assurance":"Audit objectives;Audit planning;Audit risk model;Materiality;Internal control evaluation;Audit evidence;Audit sampling;Analytical procedures;Audit documentation;Fraud responsibilities of auditor;Going concern;Written representations;Audit report types;Key audit matters;Audit of cash and bank;Audit of receivables;Audit of inventory;Audit of payables;Audit of revenue;Audit of expenses;Ethics and independence;Quality management in audit;Internal audit basics;Forensic audit basics",
"Taxation":"Residence status;Heads of income;Salary income;House property income;Profits and gains of business or profession;Capital gains;Income from other sources;Clubbing of income;Set off and carry forward of losses;Deductions from gross total income;Advance tax;TDS and TCS;Return filing;Assessment procedure;Appeals and revision;GST levy and supply;GST input tax credit;GST registration;GST returns;Place of supply;Customs duty basics;Transfer pricing basics;Tax planning and management;International taxation basics",
"Corporate Law":"Incorporation of company;Memorandum and articles;Prospectus and allotment;Share capital and debentures;Directors appointment;Board meetings;General meetings;Dividends;Accounts and audit under companies law;Related party transactions;Corporate social responsibility;Charges and registration;Buy back of shares;Amalgamation and reconstruction;Winding up;LLP basics;Partnership law;Contract law essentials;Negotiable instruments;Insolvency and bankruptcy basics;SEBI regulations basics;Listing obligations;Secretarial standards;Corporate governance",
"Financial Management":"Time value of money;Cost of capital;Capital structure;Dividend policy;Working capital management;Cash management;Receivables management;Inventory management in finance;Capital budgeting NPV;Capital budgeting IRR;Payback period;Risk and return;Portfolio theory basics;CAPM;Bond valuation;Equity valuation;Lease financing;Venture capital;Mutual funds basics;Derivatives basics;Foreign exchange risk;Mergers and acquisitions basics;Financial ratios advanced;Funds flow and cash flow analysis",
"Economics":"Demand and supply;Elasticity;Consumer behaviour;Production and cost;Market structures;National income;Inflation;Monetary policy;Fiscal policy;Business cycles;International trade;Exchange rates;Balance of payments;Public finance;Indian economy structure;Agriculture and industry;Services sector;Unemployment;Poverty and inequality;Economic reforms in India",
"Statistics and Quantitative Methods":"Data classification;Measures of central tendency;Measures of dispersion;Correlation;Regression;Probability basics;Bayes theorem;Binomial distribution;Poisson distribution;Normal distribution;Sampling;Estimation;Hypothesis testing;Chi square test;ANOVA basics;Time series;Index numbers;Linear programming;Matrix algebra basics;Calculus for finance;Hypothesis testing for investments;Multiple regression;Logistic regression basics;Monte Carlo simulation",
"Equity Valuation":"Dividend discount model;Free cash flow to firm;Free cash flow to equity;Residual income valuation;Price earnings multiple;EV EBITDA multiple;Price to book multiple;Sum of parts valuation;DCF sensitivity analysis;Terminal value;Cost of equity estimation;Beta estimation;Private company valuation;Valuation discounts and premiums;Industry analysis;Company analysis;Earnings quality;Forecasting financial statements;Valuation in emerging markets;ESG in valuation",
"Fixed Income":"Bond pricing;Yield to maturity;Spot rates;Forward rates;Duration;Convexity;Credit risk;Credit spreads;Securitisation;Mortgage backed securities;Interest rate risk;Repo market;Government securities;Corporate bonds;Convertible bonds;Callable bonds;Puttable bonds;Yield curve theories;Fixed income portfolio management;Immunisation",
"Derivatives":"Futures contracts;Forward contracts;Options basics;Option pricing binomial model;Black Scholes model;Option Greeks;Swaps;Interest rate derivatives;Credit derivatives;Commodity derivatives;Hedging with futures;Hedging with options;Arbitrage;Margin system;Derivatives clearing and settlement;Exotic options;Volatility smile;Value at risk basics;Stress testing;Model risk",
"Portfolio Management":"Investment policy statement;Asset allocation;Strategic asset allocation;Tactical asset allocation;Portfolio construction;Portfolio rebalancing;Performance measurement;Performance attribution;Risk adjusted returns;Sharpe ratio;Treynor ratio;Information ratio;Behavioural biases;Client profiling;Ethics in portfolio management;Global investment performance standards;Alternative investments in portfolio;Real estate investments;Private equity;Hedge funds",
"Risk Management":"Risk identification;Market risk;Credit risk;Operational risk;Liquidity risk;Value at risk;Expected shortfall;Stress testing and scenario analysis;Risk governance;Basel norms basics;Internal controls and risk;Model risk management;Climate risk;Cyber risk;Enterprise risk management;Risk appetite;Key risk indicators;Loss given default;Probability of default;Exposure at default",
"Internal Audit and Controls":"Internal audit charter;Risk based internal audit;Control design;Control testing;Segregation of duties;IT general controls;Application controls;Fraud risk assessment;Whistleblower mechanism;Audit committee;Internal financial controls;SOX basics;Control self assessment;Continuous auditing;Data analytics in audit;Report writing in audit;Follow up of audit findings;Quality assurance in internal audit;Governance risk and compliance;Three lines model",
"Information Systems Audit":"IT governance;COBIT basics;Information security policy;Access controls;Change management;Backup and recovery;Business continuity planning;Disaster recovery;Network security basics;Database controls;Cloud computing risks;Cybersecurity audit;Privacy and data protection;System development life cycle;IT project governance;Incident management;Vulnerability assessment;Penetration testing basics;Digital forensics basics;AI governance basics",
"Banking and Credit":"Banking system in India;Reserve Bank functions;Deposits and advances;KYC and AML in banks;Credit appraisal;Working capital finance;Term loans;Non performing assets;Provisioning norms;Capital adequacy;Priority sector lending;Trade finance;Letters of credit;Bank guarantees;Digital banking;Payment systems;Treasury operations in banks;Asset liability management;Interest rate risk in banking book;Retail banking products",
"Treasury Management":"Cash forecasting;Liquidity management;Working capital cycle;Bank relationship management;Short term investments;Short term borrowing;Foreign exchange hedging;Interest rate hedging;Treasury policy;Treasury controls;Payment factory;Cash pooling;Notional pooling;Supply chain finance;Trade finance instruments;Debt capital markets;Money market instruments;Treasury technology;Fraud prevention in treasury;Regulation of treasury",
"Financial Planning":"Goal based planning;Cash flow planning;Net worth statement;Emergency fund;Risk profiling;Asset allocation for individuals;Retirement corpus calculation;Annuities;National Pension System;Employees Provident Fund;Public Provident Fund;Mutual fund selection;Direct equity basics;Gold investment;Real estate in personal finance;Tax efficient investing;Estate planning basics;Will and nomination;Behavioural finance in advice;Fee only advice model",
"Insurance":"Principles of insurance;Life insurance products;Term insurance;Endowment plans;Unit linked insurance plans;Health insurance;Motor insurance;Fire insurance;Marine insurance;Liability insurance;Reinsurance basics;Underwriting;Claims management;Insurance regulation in India;Actuarial pricing basics;Reserving basics;Solvency margin;Group insurance;Micro insurance;Insurance distribution;Policyholder protection",
"Actuarial Science":"Survival models;Life tables;Mortality rates;Annuities certain;Life annuities;Life insurance premiums;Policy reserves;General insurance reserving;Chain ladder method;Credibility theory;Risk theory;Ruin probability;Pension mathematics;Defined benefit plans;Defined contribution plans;Stochastic modelling;Copulas basics;Extreme value theory;Actuarial professionalism;Actuarial control cycle",
"Business Valuation":"Valuation approaches;Income approach;Market approach;Asset approach;Discount rate selection;Capitalisation rate;Normalisation of earnings;Working capital adjustments;Debt free cash flow;Minority interest;Control premium;Marketability discount;Valuation of startups;Valuation of intangible assets;Brand valuation;Valuation for financial reporting;Valuation under insolvency;Fair value hierarchy;Valuation report writing;Valuation standards",
"Insolvency and Corporate Restructuring":"Corporate insolvency resolution process;Liquidation process;Committee of creditors;Resolution plan;Moratorium;Claims verification;Information memorandum;Pre pack insolvency;Personal insolvency basics;Cross border insolvency;Voluntary liquidation;Fast track insolvency;Avoidance transactions;Fraudulent trading;Wrongful trading;Insolvency professional duties;Valuation in insolvency;Distribution waterfall;NCLT procedure basics;IBC amendments overview",
"ESG and Sustainability":"ESG factors;Sustainability reporting;GRI standards;ISSB standards;TCFD recommendations;Climate scenario analysis;Carbon accounting;Scope 1 2 3 emissions;Green bonds;Social bonds;Sustainability linked loans;BRSR reporting India;Corporate social responsibility India;Human rights due diligence;Supply chain sustainability;Biodiversity risk;Water risk;Circular economy;ESG ratings;Greenwashing",
"Data Analytics for Finance":"Excel formulas for finance;Pivot tables;Power Query;Power BI data modelling;DAX measures;Dashboard design;Data cleaning;SQL select queries;SQL joins;Python pandas basics;Python visualisation;Automation with macros;Reconciliation automation;Anomaly detection in finance;Forecasting with data;KPI design;MIS reporting;Data governance;Master data management;ERP finance processes",
"Accounting Software and ERP":"Chart of accounts design;TallyPrime vouchers;GST in Tally;Payroll in accounting software;Inventory in accounting software;QuickBooks chart of accounts;Xero bank reconciliation;Zoho Books invoicing;SAP FI general ledger;SAP accounts payable;SAP accounts receivable;SAP asset accounting;Oracle Financials general ledger;Oracle payables;Oracle receivables;Month end close process;User access and segregation in ERP;Audit trail in accounting software;E invoicing India;E way bill basics",
"Ethics and Professional Skills":"Professional ethics;Integrity and objectivity;Confidentiality;Professional competence;Conflict of interest;Whistleblowing;Business communication;Report writing;Presentation skills;Negotiation skills;Teamwork;Time management;Critical thinking;Professional scepticism;Documentation skills;Client relationship management;Leadership basics;Emotional intelligence;Workplace diversity;Continuing professional development",
"Business Strategy":"SWOT analysis;PESTLE analysis;Porter five forces;Value chain analysis;Competitive advantage;Corporate strategy;Business level strategy;Growth strategies;Diversification;Mergers and acquisitions strategy;Strategic planning process;Key performance indicators;Benchmarking;Innovation management;Digital transformation;Platform business models;Pricing strategy;Market entry strategy;Risk in strategy;Change management",
"Operations and Supply Chain":"Operations management basics;Supply chain management;Inventory control systems;Just in time;Lean management;Six sigma basics;Quality management;Procurement process;Vendor management;Logistics management;Warehouse management;Production planning;Capacity planning;Project management basics;Critical path method;PERT;Service operations;Outsourcing;Business process reengineering;ERP in operations",
}

topic_rows=[]; seen=set()
for subject, topics in TOPIC_BANK.items():
    for i,t in enumerate(topics.split(';'),1):
        key=t.lower()
        if key in seen: continue
        seen.add(key)
        topic_rows.append(dict(topic_id=slug(t),topic=t,subject=subject,
            difficulty='Foundation' if i<=7 else 'Intermediate' if i<=14 else 'Advanced',
            learn_search_url='https://www.google.com/search?q='+quote_plus(t+' explained accounting finance'),
            video_search_url='https://www.youtube.com/results?search_query='+quote_plus(t+' lecture'),
            practice_search_url='https://www.google.com/search?q='+quote_plus(t+' practice questions pdf')))

STANDARDS=[
"IFRS 1 First-time Adoption","IFRS 2 Share-based Payment","IFRS 3 Business Combinations","IFRS 5 Non-current Assets Held for Sale","IFRS 7 Financial Instruments Disclosures","IFRS 8 Operating Segments","IFRS 9 Financial Instruments","IFRS 10 Consolidated Financial Statements","IFRS 11 Joint Arrangements","IFRS 12 Disclosure of Interests in Other Entities","IFRS 13 Fair Value Measurement","IFRS 15 Revenue from Contracts with Customers","IFRS 16 Leases","IFRS 17 Insurance Contracts","IFRS 18 Presentation and Disclosure in Financial Statements","IAS 1 Presentation of Financial Statements","IAS 2 Inventories","IAS 7 Statement of Cash Flows","IAS 8 Accounting Policies","IAS 10 Events after the Reporting Period","IAS 12 Income Taxes","IAS 16 Property Plant and Equipment","IAS 19 Employee Benefits","IAS 21 Foreign Exchange","IAS 23 Borrowing Costs","IAS 24 Related Party Disclosures","IAS 27 Separate Financial Statements","IAS 28 Investments in Associates","IAS 33 Earnings per Share","IAS 36 Impairment of Assets","IAS 37 Provisions and Contingencies","IAS 38 Intangible Assets","IAS 40 Investment Property","IAS 41 Agriculture",
"SA 200 Overall Objectives of Auditor","SA 210 Agreeing Terms of Audit Engagements","SA 230 Audit Documentation","SA 240 Fraud in Audit","SA 250 Laws and Regulations in Audit","SA 260 Communication with Those Charged with Governance","SA 265 Communicating Deficiencies in Internal Control","SA 300 Planning an Audit","SA 315 Identifying and Assessing Risks","SA 320 Materiality in Audit","SA 330 Auditor Responses to Assessed Risks","SA 450 Evaluation of Misstatements","SA 500 Audit Evidence","SA 501 Audit Evidence Specific Considerations","SA 505 External Confirmations","SA 510 Initial Audit Engagements","SA 520 Analytical Procedures","SA 530 Audit Sampling","SA 540 Auditing Accounting Estimates","SA 550 Related Parties","SA 560 Subsequent Events","SA 570 Going Concern","SA 580 Written Representations","SA 600 Using Work of Another Auditor","SA 610 Using Work of Internal Auditors","SA 620 Using Work of Auditor Expert","SA 700 Forming Opinion and Reporting","SA 701 Key Audit Matters","SA 705 Modifications to Opinion","SA 706 Emphasis of Matter","SA 710 Comparative Information","SA 720 Other Information",
]
for t in STANDARDS:
    if t.lower() in seen: continue
    seen.add(t.lower())
    topic_rows.append(dict(topic_id=slug(t),topic=t,subject='Accounting and Auditing Standards',difficulty='Advanced',
        learn_search_url='https://www.google.com/search?q='+quote_plus(t+' summary pdf'),
        video_search_url='https://www.youtube.com/results?search_query='+quote_plus(t+' lecture'),
        practice_search_url='https://www.google.com/search?q='+quote_plus(t+' questions')))
write_csv(DATA/'topics.csv', topic_rows)

# Articles and search links: 12 per course
LINK_TYPES=[
("Official website","{official}"),
("Google search","https://www.google.com/search?q={q}"),
("Google News","https://news.google.com/search?q={q}"),
("Articles and guides","https://www.google.com/search?q={q2}"),
("Syllabus PDF search","https://www.google.com/search?q={q3}"),
("Fees search","https://www.google.com/search?q={q4}"),
("Eligibility search","https://www.google.com/search?q={q5}"),
("Exam dates search","https://www.google.com/search?q={q6}"),
("Pass rate search","https://www.google.com/search?q={q7}"),
("Salary India search","https://www.google.com/search?q={q8}"),
("Jobs search","https://www.google.com/search?q={q9}"),
("YouTube lectures","https://www.youtube.com/results?search_query={q10}"),
]
article_rows=[]
for c in courses:
    base=f"{c['name']} {c['short_name']}"
    vals=dict(official=c['official_url'],
      q=quote_plus(base), q2=quote_plus(base+' guide article career scope'),
      q3=quote_plus(base+' syllabus subjects pdf'), q4=quote_plus(base+' fees official'),
      q5=quote_plus(base+' eligibility exemptions official'), q6=quote_plus(base+' exam dates official'),
      q7=quote_plus(base+' pass rate result'), q8=quote_plus(c['short_name']+' salary India per annum'),
      q9=quote_plus(c['short_name']+' jobs India'), q10=quote_plus(base+' explained lecture'))
    for label,template in LINK_TYPES:
        article_rows.append(dict(course_id=c['id'],course=c['short_name'],category=c['category'],link_type=label,url=template.format(**vals),
            note='Opens external search or official site. Verify facts on official body page.'))
write_csv(DATA/'articles_search.csv', article_rows)

ROLES=[
("Accountant","Accounting;Excel;GST;TDS;Reconciliation","Accounting & Reporting"),
("Audit Associate","Audit evidence;Documentation;Excel;Professional scepticism","Accounting & Reporting"),
("Internal Auditor","Controls;Risk assessment;Report writing;Data analytics","Audit, Risk & Governance"),
("Tax Consultant","Income tax;GST;Research;Client communication","Taxation"),
("FP&A Analyst","Budgeting;Forecasting;Excel modelling;Variance analysis","Management Accounting & FP&A"),
("Cost Accountant","Costing;Variance analysis;Inventory;MIS","Management Accounting & FP&A"),
("Financial Reporting Analyst","IFRS;Ind AS;Consolidation;Excel","Accounting & Reporting"),
("Equity Research Analyst","Valuation;Financial modelling;Industry research;Writing","Investment & Markets"),
("Risk Analyst","VaR;Statistics;Excel;Python;Risk reporting","Investment & Markets"),
("Credit Analyst","Financial statement analysis;Credit appraisal;Industry analysis","Banking, Credit & Treasury"),
("Treasury Analyst","Cash forecasting;Liquidity;FX hedging;Banking operations","Banking, Credit & Treasury"),
("Financial Planner","Goal planning;Insurance;Tax basics;Client communication","Financial Planning, Wealth & Insurance"),
("Wealth Adviser","Investments;Risk profiling;Portfolio review;Compliance","Financial Planning, Wealth & Insurance"),
("Actuarial Analyst","Probability;Statistics;Excel;R or Python;Modelling","Actuarial & Insurance Science"),
("Valuation Analyst","DCF;Multiples;Due diligence;Report writing","Valuation, Insolvency & Corporate"),
("Insolvency Associate","IBC;Claims;Legal drafting;Financial analysis","Valuation, Insolvency & Corporate"),
("Finance Data Analyst","Excel;Power BI;SQL;Data cleaning;Dashboards","Finance Technology & Data"),
("ERP Finance Consultant","ERP processes;Accounting;Controls;Implementation","Finance Technology & Data"),
("Compliance Officer","Regulation;Controls;Documentation;Training","Audit, Risk & Governance"),
("Fraud Examiner","Investigation;Interviewing;Forensic accounting;Evidence","Audit, Risk & Governance"),
("Company Secretary","Companies law;Board process;Filings;Governance","Audit, Risk & Governance"),
("Chief Financial Officer","Strategy;Reporting;Treasury;Tax;Leadership","Accounting & Reporting"),
("Finance Business Partner","FP&A;Business partnering;Pricing;Decision support","Management Accounting & FP&A"),
("ESG Analyst","ESG reporting;Carbon accounting;Research;Data analysis","Valuation, Insolvency & Corporate"),
]
role_rows=[dict(role=r,key_skills=s,related_category=cat,
  jobs_search_url='https://www.google.com/search?q='+quote_plus(r+' jobs India'),
  salary_search_url='https://www.google.com/search?q='+quote_plus(r+' salary India'),
  skills_search_url='https://www.google.com/search?q='+quote_plus(r+' skills required')) for r,s,cat in ROLES]
write_csv(DATA/'roles.csv', role_rows)

FEATURES=[
("Overview dashboard with counts and charts","In revised zip","Overview screen"),
("Featured and recently viewed courses","In revised zip","Overview and session state"),
("100 accounting and finance courses","In revised zip","data/courses.csv has exactly 100 rows"),
("Search with short names CA CPA ACCA","In revised zip","Explore Courses"),
("Category country body role mode budget filters","In revised zip","Explore Courses"),
("Education level filter","In revised zip","Explore Courses"),
("Grid and list views","In revised zip","Explore Courses"),
("Course profile with tabs and many comparison factors","In revised zip","Explore Courses profile"),
("Compare 2 to 6 courses with charts","In revised zip","Compare screen"),
("Comparison CSV and Excel download","In revised zip","Compare screen"),
("Eligibility checker","In revised zip","Eligibility and Exemptions"),
("Exemptions explorer","Partial","Guidance plus official search links, exact exemptions must be verified with body"),
("Registration checklist","In revised zip","Eligibility and Exemptions checklist generator"),
("Recommendation Lab presets weights reasons","In revised zip","Recommendation Lab"),
("Budget sensitivity check","In revised zip","Recommendation Lab"),
("Guided step by step course finder","In revised zip","Course Finder"),
("Career roles and skills table","In revised zip","Careers and Skills Gap"),
("Skills gap view and radar chart","In revised zip","Careers and Skills Gap"),
("Fee calculator with user entered fees","In revised zip","Fees and Planning, no invented fee quote"),
("INR to USD at user rate","In revised zip","Fees and Planning"),
("Fee CSV download","In revised zip","Fees and Planning"),
("Syllabus subject search","In revised zip","Syllabus and Topics"),
("Topic bank with search and video links","In revised zip",f"data/topics.csv has {len(topic_rows)} unique topics"),
("6000 unique topics","Not padded","Topic bank is curated and editable. It is not inflated with repeated or dummy topics."),
("Topic coverage comparison","In revised zip","Syllabus and Topics coverage table"),
("Study planner with CSV and ICS","In revised zip","Study Planner"),
("Saved study plans","Partial","Save in session and export or import JSON. Public hosting needs login database for permanent per user storage."),
("Saved shortlist","In revised zip","Saved Workspace with export and import"),
("Saved comparisons","Partial","Save in session and export or import JSON"),
("Own exam calendar entries","In revised zip","Exams Pass Rates and Jobs, add entries and download ICS"),
("Exam dates pass rates salary bundled numbers","Not fabricated","Search links plus user verified entry form. No invented dates rates or salaries."),
("Articles online list clickable","In revised zip","Articles and Web Search, 12 link types per course"),
("Google like web search view","In revised zip","Articles and Web Search opens Google News YouTube and official links"),
("Data sources page","In revised zip","Data Sources and Validation"),
("Source beside each fact","Partial","Official link per course and search link per fact type. Exact fee date and pass rate still need official page check."),
("Settings clear saved data download catalogue","In revised zip","Settings and Help"),
("Dark theme","In revised zip","Theme toggle in sidebar"),
("Light theme","In revised zip","Theme toggle in sidebar"),
("Custom animated hero and CSS","In revised zip","assets/styles.css and Overview hero"),
("Data import upload CSV","In revised zip","Data Editor and Import"),
("Data editor download edited catalogue","In revised zip","Data Editor and Import"),
("Admin page","Partial","Local data editor only. No public admin login is claimed."),
("User accounts and login","Not included","Needs authentication and managed database. Export import workspace is provided instead."),
("Live web search scraping browser automation","Not included","Clickable search links are provided. Scraping can break and may violate site terms."),
("200 field data dictionary","Partial","Dictionary covers actual fields in bundled files, not padded to 200."),
("Version wise browser storage","Partial","Workspace export import JSON with version field"),
("Tests","In revised zip","tests/test_core.py"),
("README with sections badges features structure","In revised zip","README.md"),
("Dockerfile and one click launchers","In revised zip","Dockerfile run_windows.bat run_mac_linux.sh"),
("GitHub Actions automated checks","In revised zip",".github/workflows/tests.yml"),
("Render and Procfile deployment files","In revised zip","render.yaml and Procfile"),
]
feature_rows=[dict(feature=f,status=s,note=n) for f,s,n in FEATURES]
write_csv(DATA/'feature_audit.csv', feature_rows)

# Data dictionary for actual fields
all_tables=dict(courses=courses,subjects=subject_rows,topics=topic_rows,articles_search=article_rows,roles=role_rows,feature_audit=feature_rows)
dict_rows=[]
for table,rows in all_tables.items():
    if not rows: continue
    for field in rows[0].keys():
        dict_rows.append(dict(table=table,field=field,meaning=field.replace('_',' ').capitalize(),
            editable='Yes, edit CSV or Excel then re-upload or replace file',
            example=str(rows[0].get(field,''))[:120]))
write_csv(DATA/'data_dictionary.csv', dict_rows)

# Excel workbook editable
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter
wb=Workbook(); wb.remove(wb.active)
def add_sheet(title, rows):
    ws=wb.create_sheet(title[:31])
    if not rows: return
    fields=list(rows[0].keys())
    ws.append(fields)
    for r in rows: ws.append([r.get(f,'') for f in fields])
    fill=PatternFill('solid',fgColor='1F4E79'); font=Font(color='FFFFFF',bold=True)
    for cell in ws[1]:
        cell.fill=fill; cell.font=font; cell.alignment=Alignment(wrap_text=True,vertical='center')
    ws.freeze_panes='A2'; ws.auto_filter.ref=ws.dimensions
    for i,f in enumerate(fields,1):
        ws.column_dimensions[get_column_letter(i)].width=min(42,max(14,len(f)+4))
    ws.sheet_properties.pageSetUpPr.fitToPage=True
add_sheet('Courses_100',courses)
add_sheet('Subjects_Map',subject_rows)
add_sheet('Topics',topic_rows)
add_sheet('Articles_Search',article_rows)
add_sheet('Roles',role_rows)
add_sheet('Feature_Audit',feature_rows)
add_sheet('Data_Dictionary',dict_rows)
wb.save(BASE/'Nexus_Data_Editable.xlsx')

print('courses',len(courses))
print('subjects rows',len(subject_rows))
print('topics unique',len(topic_rows))
print('article links',len(article_rows))
print('roles',len(role_rows))
print('features',len(feature_rows))
print('dictionary fields',len(dict_rows))
print('categories', {k:len(v) for k,v in GROUPS.items()})
