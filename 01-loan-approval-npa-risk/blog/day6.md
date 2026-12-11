# #1 Vehicle Loan Early-Default Risk (L&T) — Day 6: Power BI Dashboard

> Draft by Claude — Raj to edit. Every dashboard value is checked against `powerbi/data/expected_values.json` (DAX via the Power BI MCP).

## Aaj ka goal
Ek dashboard jo CRO 10 second mein samjhe: kya maang rahe hain, kitne ka hai, aur kis assumption par tika hai.

## Kya kiya
1. **Dashboard code se banaya** (PBIP/PBIR): `build_report.py` pages likhta hai, `model_brief_measures.py` DAX measures. Desktop mein haath se kuch nahi.
2. **Page 0 "Brief":** 100 logon ki picture (har figure = ek borrower), "the ask", ₹ waterfall, break-even card, 4 borrower profiles.
3. **What / Why / What next / Model / Method** pages, scenario buttons (Base / Pessimistic / Optimistic / Custom), 6 what-if sliders, state → branch drill-through, tooltip page.
4. **Stakeholder review (VP Risk view)** ke baad "the ask" ko phased pilot banaya: month 1 sirf Red (riskiest 5%).
5. **Theme:** website ka dark theme hata ke light BI theme. Rang ka matlab benchmark se: red = average se 2+ pp upar, amber = ±2 pp, green = neeche, aur hamesha ▲●▼ + words ke saath.

```dax
// one highlight + benchmark colour, never colour alone
KPI Color Default = SWITCH ( [KPI Status Default], "good", "#1B7F3B", "watch", "#B26A00", "bad", "#C62828", "#6B7280" )
```

## Decision log
- **Logistic = champion, XGBoost = challenger,** kyunki 20% review par XGBoost sirf +₹0.05 cr (+2.6%) aur +163 defaulters deta hai, jabki logistic explainable hai. Swap rule: challenger tab hi aayega jab 3 mahine lagatar ≥ 10% zyada net value de.
- **"Optimum capacity" nahi dikhaya,** kyunki net curve ka peak (~77%) poori tarah unverified assumptions (LGD, prevent) se aata hai. Pehle sasta information khareedo: Red 5% pilot.
- **Dashboard light theme par,** kyunki dark brand website ke liye hai; BI mein rang ko business meaning dena tha (achha / dhyan do / kharab).
- **Random benchmark = expected value** (₹0.76 cr), ek random draw nahi, taaki number har refresh par same rahe.

## Galti / surprise + fix
- **Lambe text cards 488 px par kat rahe the.** Sentence cards hata ke number cards lagaye (Model Value over Random, Break-even Prevent %): number 1 second mein padh liya jaata hai.
- **Desktop ne TMDL ko `\r\r\n` line endings mein likha** aur kuch DAX variable names (`cells`, `avg`) reject kiye. Script ab bytes likhti hai; variables rename kiye.
- **Honest self-review:** pehle version ko 7/10 diya (labels chhote, text zyada). Polish sprint mein bigger labels, kam text, formatted tables.

## Insight
Dashboard ka sabse zaroori hissa chart nahi, **"The ask" box** hai: kya approve karna hai, kitne files roz, aur GO kab bolenge. Baaki saare pages us ek decision ko support karte hain.
