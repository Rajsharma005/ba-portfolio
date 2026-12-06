# #1 Vehicle Loan Early-Default Risk (L&T) — Day 2: Data Cleaning + EDA

> Draft by Claude — Raj to edit. Every number comes from `data/eda_results.json`.

## Aaj ka goal
2,33,154 two-wheeler loans mein ye dekhna ki disbursal ke waqt kaunse signals pehli EMI miss hone se **associated** hain.

## Kya kiya
1. Dataset swap kiya: Dream Housing (614 rows, sirf approval) ki jagah L&T (2,33,154 rows, pehli EMI ka default). Purana kaam `archive/` mein rakha.
2. Day 1 dobara kiya: profile script, data dictionary, SCQA aur KPI tree.
3. Cleaning: DOB ka century fix kiya, "1yrs 11mon" ko months mein badla, bureau band aur "no history" flag banaya, aur out-of-time split label (Aug–Sep train, Oct test) lagaya.
4. EDA: 5 charts banaye, har title computed numbers se bana hai.

```python
future = dob > df["disbursal_date"]                    # 2-digit year: '01-01-84' fine, '01-01-68' -> 2068!
df["date_of_birth"] = dob.where(~future, dob - pd.DateOffset(years=100))
```

## Decision log
- **Dataset badla,** kyunki purane data mein default label hi nahi tha. Uspar "NPA risk" ka claim jhooth hota.
- **Target ko "early default" kaha, NPA nahi,** kyunki pehli EMI miss hona aur 90+ din overdue (NPA) alag cheezein hain.
- **Score 0 ko alag category banaya,** kyunki 1,16,950 rows mein 0 ka matlab "no bureau history" hai, low score nahi.
- **Signals ko effect size se rank kiya, p-value se nahi,** kyunki 2.3 lakh rows mein har gap ka p ≈ 0 aa jaata hai.
- **October ko out-of-time test rakha,** kyunki asli deployment mein model hamesha aage ke mahine par chalta hai.

## Galti / surprise + fix
- **Surprise:** 19,866 logon ki DOB disbursal date ke *baad* aa rahi thi, kyunki pandas "68" ko 2068 padhta hai. 100 saal ghata kar fix kiya. Ab umar 18 se 69.1 saal ke beech hai.
- **Surprise:** Dream Housing mein ek hi driver (credit history) sab kuch bata deta tha. Yahan koi ek magic signal nahi hai.

## Insight
Aadhe borrowers (50.16%) ka bureau score hi nahi hai, aur unka default 23.13% hai, jo overall 21.71% se zyada hai. In logon ke liye bhi **LTV** kaam karta hai: LTV ≤60 par default 14.28% hai aur 85–90 par 29.69%. Yaani jahan score nahi hai, wahan LTV ko risk lever ki tarah use kar sakte hain. Ye abhi association hai; model Day 3 se banega.
