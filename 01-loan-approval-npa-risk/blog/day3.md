# #1 Vehicle Loan Early-Default Risk (L&T) — Day 3: Feature Eng. + Baseline

> Draft by Claude — Raj to edit. Numbers come from `data/baseline_results.json`.

## Aaj ka goal
Ye check karna ki ek simple model October 2018 ke borrowers ko risk ke hisaab se random aur ek simple rule se behtar rank kar paata hai ya nahi.

## Kya kiya
1. **Split:** Aug–Sep par train (1,34,790 loans), Oct par test (98,364). Test ko "future" maana.
2. **Features:** 35 features chune. Baaki har column ko code mein reason ke saath exclude kiya (age, pincode, employee code, state, branch, dealer).
3. **Leakage check:** dates aur IDs overlap nahi karte, aur koi akela feature AUC 0.573 se upar nahi gaya.
4. **3 approaches compare kiye:** random flagging, bureau band × LTV rule, aur Logistic Regression.

```python
lr = Pipeline([("pre", pre), ("clf", LogisticRegression(max_iter=3000))])
lr.fit(train[NUM + CAT], y_tr)          # sirf Aug–Sep par fit; October ko chhua tak nahi
```

## Decision log
- **Accuracy headline mein nahi rakhi,** kyunki October mein 76.49% loans "no default" the. "Sabko safe bolo" waala model bhi 76.49% accurate dikhta.
- **"Top 20% list" metric chuna,** kyunki underwriting team sab files check nahi kar sakti. 20% ek assumption hai, lender ka fact nahi.
- **Bootstrap kiya,** taaki pata chale ki model ka gain sirf luck to nahi. 95% CI +0.035 se +0.042 tak hai, zero se door.

## Galti / surprise + fix
- **Surprise:** test PR-AUC (0.323) train (0.297) se zyada aaya. Wajah: October mein default rate zyada tha (23.51% vs 20.39%), aur PR-AUC base rate ke saath badhta hai. Isliye ye overfitting nahi hai.
- **Seekh:** ROC-AUC 0.62 hai, yaani signal kamzor hai. Iska claim "prioritisation" ka hai, "prediction" ka nahi.

## Insight
Top 20% risk list mein model **29.4%** defaulters pakadta hai. Simple rule 25.8% aur random 20.0% pakadte hain. October mein ye 836 extra defaulters hain (6,796 − 5,960), bina review list badhaye.
