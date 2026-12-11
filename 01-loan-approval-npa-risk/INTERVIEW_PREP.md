# Interview Prep — Project 01 (Vehicle Loan Early-Default Risk, L&T)

> Raj ke rehearsal ke liye. Har number code se aaya hai. Sources: `data/model_results.json`, `data/pilot_power.json` (champion sensitivity), `data/impact_results.json`, `data/pilot_power.json`, `cleaning_log.md`, `impact.md`, `golden_tests.md`.
> Answer ka tareeka: pehle 1 line ka jawab, phir number, phir "isliye humne kya kiya".

## 30-second pitch
2,33,154 two-wheeler loans mein **21.71%** borrowers ne pehli EMI miss ki. Aadhe applicants ki bureau history hi nahi hai (50.16%), isliye sirf bureau score se screening nahi ho sakti. Maine ek logistic scorecard banaya jo har mahine naye loans ko rank karta hai. October out-of-time test par top 20% review karne se **29.48%** defaulters pakde gaye (random ka **1.47×**). Base assumptions par yeh random review se **₹1.19 cr/month** zyada deta hai. Lekin review sach mein kitna loss rokta hai, yeh unknown hai. Isliye meri recommendation full rollout nahi hai: pehle ek pre-registered go/no-go rule ke saath **3-month randomised pilot**.

---

## 12 likely questions

### 1. Random split ki jagah out-of-time (OOT) split kyun?
- Model ko future months par chalna hai, isliye test bhi future month par kiya: Aug–Sep (1,34,790) par train, Oct (98,364) par test.
- Default rate mahine-dar-mahine badalta hai: **21.57% / 19.19% / 23.51%**. Random split is drift ko chhupa deta aur score zyada achha dikhata.
- Tuning Aug → Sep par ki, October sirf **ek baar** touch kiya.

### 2. Accuracy kyun nahi, PR-AUC aur recall kyun?
- Default sirf 21.71% hai. "Sab theek hai" bolne wala model bhi ~78% accurate hoga, jo bekaar hai.
- Business sawaal hai: "review capacity ke andar kitne defaulters pakde?" Isliye **recall@top 20%** headline hai, aur PR-AUC ranking quality dikhata hai (random baseline = default rate).

### 3. ROC-AUC sirf ~0.62–0.63 hai, phir bhi kaam ka kyun?
- Model ka kaam har borrower ka perfect prediction nahi, **queue ko rank karna** hai.
- Top 20% mein logistic **6,818** defaulters pakadta hai, random review **4,632**. Yeh **1.47×** lift hai.
- ₹ mein: base assumptions par **₹1.95 cr** net vs random ka **₹0.76 cr** (expected value).
- Imaandari wali baat: zyada tar defaulters (70%+) phir bhi queue ke bahar rehte hain. Yeh limitation maine report mein likhi hai.

### 4. XGBoost behtar tha, phir logistic champion kyun?
- Gap chhota hai. PR-AUC mein +0.0109 (bootstrap 95% CI 0.0079–0.0137, toh asli hai par chhota). 20% par net ₹2.00 cr vs ₹1.95 cr, yaani sirf +₹0.05 cr (+2.6%).
- Application scoring mein industry practice explainable scorecard hai: reason codes, model-risk review, aur aasaan maintenance. EBA ki Dec 2026 innovation factsheet bhi kehti hai ki creditworthiness assessment abhi mainly traditional/supervised models par hai.
- Champion overfit bhi nahi karta: PR-AUC train 0.297 vs October 0.324 (XGBoost: 0.384 vs 0.335).
- XGBoost **challenger** hai. Swap rule (yeh hamari policy hai): challenger tab hi champion banega jab operating point par **≥10% zyada net value, 3 consecutive months** tak de.

### 5. Exposure, loss aur NPA mein kya fark hai?
- **Exposure:** defaulters ko diya gaya amount, **₹284.79 cr** (₹ assumed). Yeh loss nahi hai.
- **Loss** = exposure × LGD (jo recovery ke baad bacha). Hum LGD nahi jaante, isliye base 25% assume kiya (range 10–40%).
- **NPA** = 90+ din overdue (RBI). Hamara target *first-EMI miss* hai, NPA nahi. Isliye hum "early-default risk" bolte hain, "NPA prediction" kabhi nahi.

### 6. LGD ka matlab kya hai aur tumne kaise liya?
- Defaulter ke amount ka woh hissa jo finally doob jaata hai.
- India ke two-wheeler loans ke liye public LGD number nahi mila (web search, 7 Dec), isliye yeh judgement assumption hai.
- Sensitivity: LGD akela logistic champion ke 20% result ko **₹0.04 cr se ₹3.86 cr** tak le jaata hai (base ₹1.95 cr). Isliye yeh lender data se replace hona chahiye.

### 7. Age, pincode, employee code model mein kyun nahi?
- **Age:** fairness-sensitive hai. **Pincode:** geographic redlining ka risk. **Employee code:** process attribute hai, customer ki khoobi nahi.
- Yeh sirf monitoring aur fairness reporting ke liye hain (har mahine age band ke hisaab se flag rate, flag precision aur defaulters caught). October ka result Q14 mein.
- Model mein sirf pre-disbursal information hai: 32 numeric + 3 categorical features, aur har exclusion code mein assert kiya gaya hai.

### 8. Calibration drift kya hai aur kya fark padta hai?
- Train default rate 20.39% tha, October 23.51%. Champion October ko **har decile mein 2.3–3.4 pp under-predict** karta hai (XGBoost: 2.6–4.0 pp).
- Isliye score sirf **ranking** ke liye use hota hai, probability ko expected loss maan kar nahi.
- ₹ impact October ke **actual outcomes** par backtest kiya, model probabilities par nahi.
- Deploy ke baad: monthly default rate, score drift aur calibration track karo; quarterly retrain.

### 9. Red / Amber / Green bands ka logic kya hai?
- Har mahine champion ke rank par cut: Red = top 5%, Amber = agle 15%, Green = baaki 80%. Score par koi fixed cutoff nahi, kyunki rank-based queue mein workload fixed rehta hai chahe score drift ho.
- October: **Red** 4,918 loans, 40.89% default · **Amber** 14,755 loans, 32.58% · **Green** 78,691 loans, 20.73%.
- Amber mein **66.34%** applicants new-to-credit hain (bureau history nahi), aur LTV high hai. Yahan bureau score kaam nahi karta, LTV lever hai.

### 10. Break-even 11.6% ka matlab kya hai?
- Top 20% review tabhi paisa banata hai jab review ek flagged defaulter ke loss ka **≥ 11.6%** rok sake. Baaki levers base par hain: margin 8%, lost-good 10%, ₹300/review.
- Sirf Red (5%) ke liye bar kam hai: **≥ 9.4%**.
- (Pehle XGBoost ranking par yeh "≥ 12%" tha. Champion logistic hai, isliye ab 11.6%.)

### 11. Seedha rollout kyun nahi, pilot kyun?
- Sabse bade do unknowns LGD aur prevent hain. Logistic champion par 20% result LGD se ₹0.04–3.86 cr aur prevent se ₹0.36–4.07 cr tak hilta hai. Saare levers pessimistic hon toh 20% review **₹2.26 cr ka loss** karta hai.
- Saari findings association hain. Review se default sach mein kam hota hai, yeh sirf randomised pilot bata sakta hai.
- Pilot ka plan aur rule neeche hai.

### 12. Project ki limitations kya hain?
- Ranking power modest hai (ROC-AUC 0.62–0.63), toh zyada tar defaulters queue ke bahar rehte hain.
- Sirf 3 mahine ka data hai (Aug–Oct 2018). Seasonality aur 2018 ke baad ke changes nahi dikhte.
- Target first-EMI miss hai, NPA nahi. ₹ units assumed hain. Saare ₹ levers illustrative hain.
- Correlation ≠ causation. Data licence clear nahi, isliye raw data git mein nahi hai.

---

## Pilot: decision rule (rehearse word-for-word)

**Rule (pilot shuru hone se pehle tay):**
> **GO only if the lower 95% confidence limit of the measured prevent rate is above break-even (11.6% for Red + Amber).**

Matlab: "kuch effect hai" kaafi nahi hai. Pilot jo range dikhaye, uske **neeche wale sire par bhi** review paisa banana chahiye. Rule pehle likhne se baad mein result dekh kar rule badalne ka scope nahi rehta (p-hacking).

**Design:** har mahine Red + Amber files ko random 50/50 mein baanto: *reviewed* vs *standard*. Outcome first-EMI default hai, aur har randomised file count hoti hai (intention-to-treat). Doosra outcome: ₹ loss per file.

**Kitna data chahiye** (`data/pilot_power.json`; α 0.025 one-sided = 95% CI, power 80%; 20,000 simulated pilots se check kiya):

| Asli prevent rate | Red + Amber: files per arm | Kitne mahine ke cohorts |
|---|---|---|
| 15% | 21,557 | 2.19 |
| 20% | 3,519 | 0.36 |
| 30% (base) | 721 | 0.07 |

- **Hamara pilot phased hai** (month 1 sirf Red, months 2–3 Red + Amber). Is design ka simulated power: asli prevent 15% → **0.82**, 20% ya zyada → 1.00, aur agar sirf break-even ke barabar → 0.02. 4th mahina jodne se 15% wala case 0.93 ho jaata hai.
- Ek mahine mein har arm mein ~9,836 files aati hain. Agar effect sirf 15% hai, toh **3 mahine ke cohorts chahiye**, isliye pilot 3 mahine ka hai.
- Agar asli prevent theek break-even ke barabar hai, toh GO sirf ~2.4% baar aata hai. Yeh jaan-boojh kar strict rakha hai.

**Outcome lag (~1 month):** first-EMI default tabhi pata chalta hai jab pehli EMI due hoti hai, yaani disbursal ke ~1 mahine baad. *(Dataset mein due date nahi hai, isliye yeh gap lender se confirm karna hai.)*

| Month | Kya hota hai |
|---|---|
| 1 | Cohort 1 randomise (sirf Red) |
| 2 | Cohort 2 randomise (Red + Amber) · **interim read** of cohort 1 |
| 3 | Cohort 3 randomise (Red + Amber) · cohort 2 read |
| 4 (end) | Cohort 3 ka outcome aata hai → **GO / no-go decision** |

**Agar no-go:** queue ko sirf monitoring ke liye rakho, aur review ki jagah doosra action test karo (jaise new-to-credit ke liye LTV cap ≤ 80).

**Sharp follow-up jo pooch sakte hain:** "Prevent = default rate mein relative kami, yeh assumption kyun?"
→ Agar review loan ko rokne ki jagah loss kam karta hai (jaise LTV kam karke), toh default-rate test effect ko under-state karega. Isliye ₹ loss per file doosra outcome hai.

---

## Traps: yeh kabhi mat bolna
- "Model NPA predict karta hai" ❌ → "first-EMI default, an early-warning signal" ✅
- "₹284.79 cr ka loss" ❌ → "₹284.79 cr exposure to first-EMI defaulters" ✅
- "Bureau score 0 = bura score" ❌ → "0 = no bureau history (1,16,950 rows)" ✅
- "LTV default cause karta hai" ❌ → "high LTV is associated with higher default" ✅
- "Accuracy X%" ❌ → recall@capacity, PR-AUC ✅

### 13. Credit officer ko kaise pata chalega ki file kyun flag hui? (reason codes)
- Logistic score log-odds mein additive hai. Har file ke liye har feature ka contribution = coefficient × (file ki value − average Aug–Sep applicant ki value). Features ko 9 signal groups mein jod kar top 3 groups dikhate hain, jo ≥ 0.05 log-odds add karein.
- Saare 19,673 Red + Amber files ke paas reasons hain. Red mein LTV & loan size **70%**, bureau **53%**, overdue **46%** files mein top-3 mein hai. Amber mein thin credit history **75%**.
- Sabse risky October file: Credit hunger (enquiries, new loans) (36 credit enquiries · 1 new loan in 6 months); LTV & loan size (LTV 89% (typical 77%) · vehicle cost ₹72,409 (typical ₹68,877)).
- Caveat: reasons association hain, cause nahi. KYC aur vehicle make sirf verify karne ke reasons hain, decline ke nahi.
- Champion ka refit purane scores ko exactly reproduce karta hai (max difference 0.0), toh reasons usi model ke hain jo deploy hoga.

### 14. Model age ke saath fair hai? Age toh model mein hai hi nahi.
- "Age bahar hai, toh fair hai" kaafi nahi: proxies (jaise thin credit history) age se jude ho sakte hain. Isliye outcome par check kiya.
- Flag precision har age band mein **32.8–36.4%**: flag ka matlab har umar mein lagbhag same risk.
- Sabse kam pass ratio **0.97** (35–45); review line 0.80 (US four-fifths rule of thumb, trigger ki tarah, legal test nahi).
- Gap: 18–25 sabse zyada default karte hain (**25.6%**) par score unke sirf **27.2%** defaulters pakadta hai, 45+ ke **32.2%**. Isko monthly track karenge; age model mein nahi daalenge.
