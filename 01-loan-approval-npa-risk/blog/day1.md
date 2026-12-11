# #1 Vehicle Loan Early-Default Risk (L&T) — Day 1: Business Understanding

> Draft by Claude — Raj to edit. Numbers come from `data/profile.json` and the README (checked by `report/check_readme.py`).

## Aaj ka goal
Problem ko sahi frame karna: kaun decide karega, kya decide karega, aur kis number se pata chalega ki decision sahi tha.

## Kya kiya
1. **Dataset badla.** Dream Housing (614 rows) mein sirf loan approval tha, default nahi. Uspar "NPA risk" bolna jhooth hota. L&T Vehicle Loan (2,33,154 loans, Aug–Oct 2018) liya, jisme pehli EMI miss hone ka label hai. Purana kaam `archive/` mein hai.
2. **Data profile:** `notebooks/01_data_profile.py`, jo rows, missing values, dates, bureau score aur amounts check karta hai.
3. **Data dictionary:** har column ka matlab aur use (`data_dictionary.md`).
4. **SCQA aur KPI tree** likha. Users: CRO (go/no-go), underwriters (kaunsi file check ho), collections (pre-EMI call list), compliance (explainable score).

```text
Situation    2,33,154 two-wheeler loans, ₹1,267.36 cr disbursed (₹ assumed)
Complication 21.71% (50,611) missed the very first EMI; half have no bureau history
Question     Disbursal ke waqt hi kaunse loans pehle review hon, aur kya review ka kharcha nikalta hai?
```

## Decision log
- **Target ko "first-EMI early default" kaha, NPA nahi,** kyunki NPA = 90+ din overdue (RBI) hota hai, jabki yahan sirf pehli EMI miss hone ka data hai.
- **₹284.79 cr ko "exposure" kaha, "loss" nahi,** kyunki defaulters ko diya gaya paisa poora doobta nahi; loss = exposure × LGD.
- **Amount ka unit ₹ maana aur likha,** kyunki source mein unit diya hi nahi hai.
- **Age, pincode, employee code ko driver nahi banaya,** kyunki ye fairness ya process ke attributes hain, customer ki creditworthiness nahi.
- **KPI = "per review kitne defaulters pakde",** accuracy nahi, kyunki target imbalanced hai (~22% default).

## Galti / surprise + fix
- **Surprise:** bureau score 0 waale 1,16,950 loans (50.16%) ka matlab "low score" nahi, "no bureau history" hai. Inhe alag segment banaya, warna model 0 ko sabse kharab score samajhta.
- **Galti jo bachayi:** pehle project "Loan Approval NPA Risk" ke naam se tha. Naam aur claim dono data ke hisaab se badle.

## Insight
Aadhe applicants ka koi credit record hi nahi hai. Isliye "bureau score se filter karo" wala simple rule aadhi book par kaam hi nahi karta. Asli sawaal ye hai: **jinke paas score nahi, unme risk kaise pehchanein?** Yahi sawaal pure project ko chalata hai.
