# #1 Vehicle Loan Early-Default Risk (L&T) — Day 4: Advanced Model + Tuning

> Draft by Claude — Raj to edit. Numbers come from `data/model_results.json`.

## Aaj ka goal
Ye check karna ki XGBoost Logistic Regression se behtar rank karta hai ya nahi, aur model kin signals par tika hai.

## Kya kiya
1. **Tuning:** Aug par train karke Sep par validate kiya. October ko chhua tak nahi. XGBoost ke 24 configs try kiye, early stopping ke saath. LR ke liye 4 values of C.
2. **Final test:** best settings ko Aug–Sep par refit kiya aur October par sirf ek baar test kiya.
3. **Bootstrap:** 500 resamples se dekha ki XGB ka gain asli hai ya luck.
4. **Review capacity table:** 5% se 50% tak, har level par kitne defaulters pakde aur kitne achhe borrowers galti se flag hue.
5. **Grouped permutation importance:** signals ko groups mein shuffle karke dekha ki model kis par tika hai.

```python
Xp[cols] = Xo[cols].iloc[idx].values   # poore group ko ek saath shuffle -> PR-AUC kitna gira?
```

## Decision log
- **October ko tuning se door rakha,** kyunki jis data par tune karo usi par score report karna khud ko dhokha dena hai.
- **XGB ko pehle se tay rule se chuna** (bootstrap CI > 0), taaki baad mein "jo achha lage wo chun lo" na ho.
- **Probabilities ko ₹ loss ke liye use nahi kiya,** kyunki October mein model har decile mein 2.5–4 pp kam predict karta hai. Ranking sahi hai, scale nahi.

## Galti / surprise + fix
- **Surprise 1:** tuning se LR par koi fark nahi pada (Sep PR-AUC 0.2787–0.2793). Signal hi limited hai.
- **Surprise 2:** XGB train par 0.384 aur test par 0.335 aaya. Thoda overfitting hai, isliye model refresh karte waqt dhyan rakhna hoga.

## Insight
Top 20% list mein XGBoost 30.18% defaulters pakadta hai (6,981), LR 29.48% (6,818). Gain chhota hai lekin real (CI +0.29 se +1.12 pp). Model sabse zyada **LTV & loan size** par tika hai (32% importance). Bureau score sirf chauthe number par hai.
