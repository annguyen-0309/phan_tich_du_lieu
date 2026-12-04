# PT10 - Phan tich hanh vi xem phim va goi y bang luat ket hop

Du an cho hoc phan Phan tich va truc quan hoa du lieu 004759, su dung MovieLens 1M.

## Chay

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
$env:PYTHONPATH="src"
python src/run_pipeline.py
streamlit run dashboard/app.py
```

Pipeline tu dong tai du lieu vao `data/raw/` va sinh ket qua vao `outputs/`.

## Noi dung da trien khai

- Tich hop 3 bang MovieLens, bao cao suc khoe truoc/sau xu ly.
- So sanh hai cach dien thieu va chuan hoa diem theo tung nguoi dung.
- Apriori tu cai, doi chieu `mlxtend`, khao sat `min_sup`/`min_conf`.
- Support, confidence, lift, Kulczynski, IR va top 5 luat.
- Decision Stump tu cai, Logistic Regression, k-fold, confusion matrix, ROC va PR.
- K-Means, phan cum phan cap, silhouette, elbow va chan dung cum.
- Do thi phim, centrality, 13 bieu do va dashboard Streamlit.

## Tep quan trong

- `src/run_pipeline.py`: pipeline D1-D6.
- `src/apriori_custom.py`: Apriori tu cai.
- `src/classifier_custom.py`: bo phan lop tu cai.
- `dashboard/app.py`: dashboard.
- `outputs/`: ket qua CSV, JSON va PNG.

Khong kem bao cao viet theo yeu cau cua nguoi dung. Nhom van can tu kiem tra, dien giai ket qua va khai bao viec su dung AI neu nop bai chinh thuc.
