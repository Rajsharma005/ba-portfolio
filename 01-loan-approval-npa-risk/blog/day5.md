# #1 Vehicle Loan Early-Default Risk (L&T) — Day 5: Business Translation

> Draft by Claude — Raj to edit. Numbers come from `data/impact_results.json`. Every ₹ figure rests on labelled assumptions.

## Aaj ka goal
Model ke ranking ko ₹ mein badalna, aur ek decision rule dena jo underwriting team kal se use kar sake.

## Kya kiya
1. **Backtest:** October ke *asli* outcomes par kiya (kaun default hua, kitna paisa diya gaya). Model probabilities use nahi ki, kyunki Day 4 mein wo kam aa rahi thi.
2. **5 assumptions,** har ek ki low/base/high range: LGD, prevent rate, margin, achhe customer khone ka rate, review cost.
3. **Calculation:** review capacity 0% se 100% tak net ₹, aur model vs rule vs random ka comparison.
4. **Sensitivity aur break-even:** kaunsi assumption result palat sakti hai.
5. **Red/Amber/Green bands** aur har band ke actions.

## Decision log
- **Rank-based queue rakhi, probability cutoff nahi,** kyunki score drift hota hai lekin "top 20%" ka workload fixed rehta hai.
- **"Pilot pehle" recommend kiya,** kyunki LGD aur prevent rate ke bina ye pata hi nahi ki review fayde ka hai ya nuksaan ka.
- **Grid 100% tak badhaya,** kyunki pehle 50% par ruk raha tha aur "best = 50%" galat signal deta.

## Galti / surprise + fix
- **Surprise:** base assumptions mein random review bhi fayde ka sauda nikla. Yaani "kitna review karein" ka jawab model nahi, assumptions de rahi thi. Isliye headline badli: model ki value = random ke upar extra (₹1.22 cr), aur capacity pilot se tay hogi.

## Insight
Top 20% review karne par October mein base case net ₹2.00 cr aata hai. Model random se ₹1.22 cr aur simple rule se ₹0.53 cr zyada deta hai. Lekin pessimistic assumptions mein yahi −₹2.20 cr ho jaata hai. Faisla do numbers par tika hai: default ka asli loss (LGD) aur review kitna rokta hai (break-even: 12%). **Pehle pilot, phir scale.**
