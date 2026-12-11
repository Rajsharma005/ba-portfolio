# #1 Vehicle Loan Early-Default Risk (L&T) — Day 7: Report, Case Study, Trust Check

> Draft by Claude — Raj to edit. Numbers come from `data/*.json`; `report/check_readme.py` re-checks README (62/62) and golden tests (40/40).

## Aaj ka goal
Project ko "analysis ho gaya" se "kisi CRO ke saamne rakh sakte hain" tak le jaana: PDF, case study, aur har number har jagah same.

## Kya kiya
1. **Pilot design** (`notebooks/08_pilot_power.py`): break-even 11.6% (Red + Amber), 9.4% (Red). GO rule: measured prevent rate ki lower 95% limit break-even se upar ho. 3-month phased pilot ki power 0.82 (agar asli prevent 15% ho).
2. **6-page PDF** (exec summary → problem → insights → model & ₹ → action plan → trust & method) aur **README case study**.
3. **Golden tests 1–14** + ek checker jo har number data se dobara nikaalta hai.
4. **Sync audit:** saari files grep kiya. Kai jagah purane XGBoost ke numbers mile (₹2.00 cr, −₹2.20 cr, Red 42.62%); sab champion par laaye.
5. **Reason codes + fairness** (`notebooks/09_reason_codes_fairness.py`) aur dashboard par naya "5 Trust" page.

```python
contrib = (Z - mu) * w          # log-odds points vs the average Aug–Sep applicant
# grouped into 9 signal groups; top 3 that add >= 0.05 log-odds = the file's reasons
assert np.allclose(logit, intercept + w @ mu + contrib.sum(axis=1))   # reasons add up to the score
```

## Decision log
- **Excel workbook skip kiya (Raj ka faisla),** kyunki koi naya insight nahi deta; har number Python + Power BI mein reproducible hai.
- **Champion ko pehle dobara fit karke check kiya** (score difference 0.0), kyunki reasons usi model ke hone chahiye jo deploy hoga.
- **Reasons ke liye 0.05 log-odds ki minimum line,** kyunki 0.0003 jaisa "reason" credit officer ke liye shor hai.
- **Fairness age par outcome se check kiya,** kyunki "age model mein nahi hai" kaafi nahi; proxies ho sakte hain.
- **Pass-ratio trigger 0.80** (US four-fifths rule of thumb), saaf likha ki ye trigger hai, legal test nahi.
- **"~190 files a working day" ko compute kiya:** ye poore Red band ka rollout tha. Pilot mein aadhi files review hoti hain → ~95 files/day (26 working days assumption).

## Galti / surprise + fix
- **Galti:** XGBoost ka faayda "+2.5%" likha tha. Rounded numbers (2.00 ÷ 1.95) se aaya; exact 2.0029 ÷ 1.9522 = **+2.6%**.
- **Badi galti:** champion ke dashboard par teen cheezein XGBoost ki thi: importance chart, calibration (2.6–4.0 pp) aur "mild overfit" (0.384 vs 0.335). Champion ke apne numbers behtar nikle: under-prediction **2.3–3.4 pp** aur **overfit nahi** (PR-AUC train 0.297 vs October 0.324).
- **Rounding mismatch:** 19.15% Python mein 19.1 aur DAX mein 19.2 dikh raha tha. JSON mein 3 decimals rakhe, ab dono jagah same.
- **Tool surprise:** MCP refresh ne badla hua CSV reload nahi kiya; Desktop ka Refresh button kiya.

## Insight
- **Red files kyun flag hoti hain:** LTV & loan size **70%**, bureau **53%**, overdue **46%** files ke top-3 reasons mein. Amber alag hai: **75%** mein thin credit history, yaani naye borrower.
- **Fair hai?** Flag precision har age band mein **33–36%**, yaani flag ka matlab har umar mein same risk. Lekin gap hai: 18–25 sabse zyada default karte hain (25.6%) par score unke sirf **27.2%** defaulters pakadta hai, 45+ ke 32.2%. Ise har mahine track karenge.
- **Sabse bada lesson:** model badla toh har deliverable mein uske numbers dhoondhne padte hain. Checker ke bina ye galtiyan PDF aur reel tak pahunch jaati.
