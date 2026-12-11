# Project #1 — Vehicle Loan Early-Default Risk (L&T)

> Draft by Claude — Raj to edit. Every number comes from code: `golden_tests.md` and `README.md` are re-checked by `report/check_readme.py` (README 62/62, golden 40/40).

**Big Idea:** Disbursal ke waqt hi riskiest 20% files ko pehle check karo. Isse first-EMI defaulters random se ~1.5× zyada pakde jaate hain. Lekin full rollout se pehle ek chhota pilot chalao, kyunki faayda ya nuksaan do aise numbers par tika hai jo abhi kisi ke paas nahi hain.

## Problem (SCQA)

| | |
|---|---|
| **Situation** | L&T ke 2,33,154 two-wheeler loans (Aug–Oct 2018), ₹1,267.36 cr disbursed (₹ assumed: source mein unit nahi hai). |
| **Complication** | 21.71% (50,611) borrowers ne **pehli hi EMI** miss ki. Aadhe applicants (50.16%) ka koi bureau history nahi hai, toh "score dekh ke filter karo" aadhi book par kaam hi nahi karta. |
| **Question** | Disbursal ke waqt jo pata hai sirf usse, kaunse loans pehle review hon? Aur kya review ka kharcha nikalta hai? |
| **Answer** | Logistic scorecard se har mahine rank karo. Red (riskiest 5%) se pilot shuru karo, phir Amber (agle 15%) jodo. Scale tabhi karo jab measured benefit break-even se upar ho. |

## Safar: 7 steps mein

**1. Business understanding.**
- Pehle Dream Housing dataset (614 rows) liya tha. Usme sirf approval tha, default ka label hi nahi. Uspar "NPA risk" bolna jhooth hota, isliye dataset badla.
- Target ko "first-EMI early default" kaha, NPA nahi. NPA = 90+ din overdue (RBI) hota hai.

**2. Data cleaning + EDA.**
- 19,866 logon ki DOB disbursal date ke *baad* aa rahi thi, kyunki pandas "68" ko 2068 padhta hai. 100 saal ghata kar fix kiya: ab umar 18.0–69.1 saal hai.
- Bureau score 0 ka matlab "low score" nahi, "no history" hai. Ise alag segment banaya.
- Sabse kaam ka signal LTV nikla: LTV ≤ 60 par default 13.90%, 85–90 par 26.00%. Credit enquiries bhi: 0 enquiry par 21.07%, 4+ par 34.93%.

**3. Baseline + leakage check.**
- Aug–Sep par train (1,34,790 loans), October par sirf ek baar test (98,364 loans, 23,130 defaulters).
- Age, pincode, employee code, state, branch aur dealer ko model se bahar rakha, har ek ka reason code mein likha.

**4. Model.**
- Riskiest 20% (19,673 files) review karne par:

  | Approach | Defaulters caught | Recall |
  |---|---|---|
  | Random | 4,632 | 20.03% |
  | Rule (bureau × LTV) | 5,960 | 25.77% |
  | **Logistic (champion)** | **6,818** | **29.48%** (lift 1.47×) |
  | XGBoost (challenger) | 6,981 | 30.18% |

- XGBoost thoda behtar hai: PR-AUC +0.0109, 95% CI 0.0079–0.0137. Matlab gain asli hai, par chhota.

**5. Business translation (₹).**
- Base assumptions par October ka hisaab: ₹3.18 cr loss bacha − ₹0.64 cr achhe customers ka margin gaya − ₹0.59 cr review kharcha = **₹1.95 cr net**.
- Isme random review se **₹1.19 cr zyada** aur rule se ₹0.47 cr zyada hai.
- Lekin LGD akela result ko ₹0.04 cr se ₹3.86 cr tak le jaata hai. Saari assumptions kharab hon toh −₹2.26 cr.

**6. Power BI dashboard.**
- 7 pages poore code se bane (PBIP), haath se kuch nahi: Brief, What, Why, What next, Model, Trust, Method.
- Light BI theme rakha. Rang ka matlab benchmark se aata hai (red / amber / green), aur hamesha ▲●▼ + words ke saath, taaki colour-blind log bhi padh sakein.

**7. Report + trust.**
- 6 page ka PDF, README case study, interview prep, 14 golden tests, aur ek checker jo har number data se dobara nikaalta hai.
- Har flagged file ke reason codes nikale, aur age band ke hisaab se fairness check kiya.

## Decision log (sabse zaroori hissa)
- **Accuracy headline mein nahi rakhi,** kyunki October mein 76.49% loans default nahi hue. "Sabko safe bolo" wala model bhi 76.49% accurate dikhta.
- **Metric = "top 20% mein kitne defaulters",** kyunki team har file check nahi kar sakti. 20% ek assumption hai, lender ka fact nahi.
- **Logistic = champion, XGBoost = challenger.**
  - XGBoost sirf +163 defaulters aur +₹0.05 cr (+2.6%) zyada deta hai.
  - Logistic har file ke reasons de sakta hai, aur use maintain karna aasaan hai.
  - Swap rule: challenger tabhi champion banega jab 3 mahine lagatar ≥ 10% zyada net value de.
- **"Optimum capacity" recommend nahi ki.** Net curve ka peak poori tarah unverified assumptions se aata hai, isliye pehle sasta information khareeda: phased pilot.
- **GO rule pehle se tay kiya:** measured prevent rate ki lower 95% limit break-even se upar honi chahiye (20% par 11.6%, sirf Red par 9.4%). 3-month phased pilot ki power 0.82 hai, agar asli prevent 15% ho.
- **Model probabilities ko ₹ ke liye use nahi kiya.** Champion October mein har decile par 2.29–3.40 pp kam predict karta hai. Ranking sahi hai, scale nahi, isliye ₹ asli outcomes par nikala.
- **Excel workbook skip kiya.** Koi naya insight nahi deta; har number Python + Power BI mein reproducible hai.

## Galtiyan jo pakdi (aur fix)
- **Model badla, numbers nahi badle.**
  - Champion logistic tha, par dashboard aur docs mein kai jagah XGBoost ke numbers reh gaye the: importance chart, calibration (2.6–4.0 pp), "mild overfit" (0.384 vs 0.335).
  - Champion ke apne numbers behtar nikle: overfit nahi hai (PR-AUC train 0.2971 vs October 0.3242).
  - Isi ke baad checker banaya, taaki koi purana number PDF ya reel tak na pahunche.
- **"+2.5%" galat tha.** Ye rounded numbers (2.00 ÷ 1.95) se aaya tha; exact hisaab se +2.6% hai.
- **"~190 files a day" pilot ka number nahi tha,** poore Red band ka tha. Pilot mein aadhi files review hoti hain, toh ~95 files per working day.
- **Reasons mein shor tha.** 0.0003 log-odds jaisi chhoti cheez bhi "reason" ban rahi thi. Minimum line 0.05 rakhi.

## Insights
1. **Jinke paas credit score nahi, unke liye LTV hi risk lever hai.** No-history borrowers mein LTV ≤ 60 par default 14.28% aur 85–90 par 29.69% hai.
2. **Red aur Amber alag wajah se flag hote hain.**
   - Red files mein LTV & loan size 70%, bureau 53% aur overdue 46% files ke top-3 reasons mein hai.
   - Amber mein 75% files ka reason thin credit history hai, yaani naye borrower.
   - Isliye dono ke actions bhi alag hone chahiye.
3. **Flag ka matlab har umar mein same risk.** Flagged files mein se har age band mein 33–36% default karte hain.
   - Gap: 18–25 sabse zyada default karte hain (25.6%), par score unke sirf 27.2% defaulters pakadta hai, jabki 45+ ke 32.2%. Ise har mahine track karna hai.
4. **Sabse bada lesson:** model ka gain chhota ho, tab bhi faisla assumptions par tika hota hai. Pilot hi bataega ki review se paisa bachta hai ya jaata hai.

*Deliverables:* README case study · 6-page PDF · 7-page Power BI dashboard · `impact.md` · `INTERVIEW_PREP.md` · `golden_tests.md`.
