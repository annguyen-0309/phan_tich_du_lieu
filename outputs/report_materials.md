# Noi dung phuc vu bao cao PT10

## D1 - Hieu nghiep vu
Ba cau hoi: (1) phim nao thuong duoc thich cung nhau; (2) co nhom khan gia nao; (3) co du doan duoc kha nang thich phim hay khong.
Tieu chi: co it nhat 5 luat co lift > 1; co phan cum co silhouette; mo hinh phan lop duoc danh gia bang F1 va ROC-AUC.

## D2-D3 - Du lieu va tien xu ly
MovieLens 1M sau tich hop co 1,000,209 dong, 6,040 nguoi dung va 3,706 phim. Kiem tra truoc/sau xem `health_before.json`, `health_after.json`; hai cach dien thieu xem `missing_strategy_comparison.json`. Diem da duoc chuan hoa theo tung nguoi dung va luu trong pipeline.

## D4a - Luat ket hop
Su dung giao dich phim co diem tu 4 sao. Nguong chot min_support=0.08, min_confidence=0.25 sau khi khao sat `rule_threshold_survey.csv`. Co 1,547 luat sau loc; 5 luat noi bat nam trong `top_5_rules.csv`. Lift lon hon 1 cho thay ve khuynh huong dong thich, khong dong nghia quan he nhan qua.

## D4b - Phan lop
Da so sanh Decision Stump, Gaussian Naive Bayes tu cai va Logistic Regression; Gaussian Naive Bayes duoc cai dat trong `classifier_custom.py`. Ket qua k-fold va ROC-AUC nam trong `classification_metrics.json`.

## D4c - Phan cum va do thi
Da so sanh K-Means va Agglomerative Clustering, chon k bang elbow va silhouette. Ket qua tot nhat: kmeans, k=2, silhouette=0.1546. Do thi phim va centrality nam trong `movie_centrality.csv`.

## D5-D6 - Khuyen nghi va han che
Dung luat lift cao de goi y phim lien quan; dung chan dung cum de ca nhan hoa; uu tien danh gia Precision@K/Recall@K khi co du lieu theo thoi gian. Han che: MovieLens la du lieu danh gia, khong phai lich su xem day du; viec gioi han phim pho bien co the bo qua phim it nguoi biet; khong suy dien quan he nhan qua tu luat.
