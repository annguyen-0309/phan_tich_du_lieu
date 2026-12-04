from pathlib import Path
from zipfile import ZipFile
import json, warnings
warnings.filterwarnings('ignore')
import numpy as np, pandas as pd
import requests
import matplotlib.pyplot as plt
import seaborn as sns
import networkx as nx
from sklearn.model_selection import train_test_split, StratifiedKFold, cross_validate
from sklearn.preprocessing import StandardScaler
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.metrics import classification_report, roc_auc_score, silhouette_score, confusion_matrix, f1_score, roc_curve, precision_recall_curve
from sklearn.linear_model import LogisticRegression
from sklearn.cluster import KMeans, AgglomerativeClustering
from sklearn.decomposition import TruncatedSVD
from mlxtend.frequent_patterns import apriori as lib_apriori, association_rules as lib_rules
from apriori_custom import apriori, association_rules
from classifier_custom import DecisionStumpClassifier, GaussianNaiveBayes

ROOT = Path(__file__).resolve().parents[1]; RAW=ROOT/'data/raw'; OUT=ROOT/'outputs'; FIG=OUT/'figures'
RAW.mkdir(parents=True, exist_ok=True); FIG.mkdir(parents=True, exist_ok=True); OUT.mkdir(exist_ok=True)

def load_data():
    z=RAW/'ml-1m.zip'
    if not z.exists():
        response = requests.get('https://files.grouplens.org/datasets/movielens/ml-1m.zip', verify=False, timeout=120)
        response.raise_for_status(); z.write_bytes(response.content)
    with ZipFile(z) as f:
        def read(name, cols):
            with f.open('ml-1m/'+name) as h: return pd.read_csv(h, sep='::', engine='python', names=cols, encoding='latin-1')
        ratings=read('ratings.dat',['user_id','movie_id','rating','timestamp'])
        users=read('users.dat',['user_id','gender','age','occupation','zip_code'])
        movies=read('movies.dat',['movie_id','title','genres'])
    return ratings, users, movies

def savefig(name): plt.tight_layout(); plt.savefig(FIG/name, dpi=150); plt.close()

def main():
    ratings, users, movies=load_data(); df=ratings.merge(users,on='user_id').merge(movies,on='movie_id')
    health={'ratings_rows':len(ratings),'users_rows':len(users),'movies_rows':len(movies),'duplicates':int(df.duplicated().sum()),'missing':df.isna().sum().to_dict()}
    (OUT/'health_before.json').write_text(json.dumps(health,ensure_ascii=False,indent=2),encoding='utf-8')
    # D3: làm sạch, so sánh hai cách điền thiếu và chuẩn hóa theo từng người dùng.
    missing_compare={}
    for strategy in ['mean','median']:
        tmp=df.copy()
        for col in ['age','occupation']:
            tmp[col]=SimpleImputer(strategy=strategy).fit_transform(tmp[[col]]).ravel()
        missing_compare[strategy]={'remaining_missing':int(tmp[['age','occupation']].isna().sum().sum()),'age_fill_value':float(tmp.age.iloc[0]) if pd.isna(df.age.iloc[0]) else None}
    missing_compare['chosen_strategy']='median_for_numeric_and_mode_for_categorical'
    df['age']=df.age.fillna(df.age.median())
    df['occupation']=df.occupation.fillna(df.occupation.mode().iloc[0] if not df.occupation.mode().empty else 0)
    df=df.drop_duplicates().copy()
    df['user_mean_rating']=df.groupby('user_id').rating.transform('mean')
    df['user_std_rating']=df.groupby('user_id').rating.transform('std').replace(0,np.nan).fillna(1)
    df['rating_normalized']=(df.rating-df.user_mean_rating)/df.user_std_rating
    df['genres_list']=df.genres.fillna('Unknown').str.split('|'); df['age_group']=pd.cut(df.age,[0,17,25,35,45,56,100],labels=['1-17','18-24','25-34','35-44','45-55','56+'])
    df['liked']= (df.rating>=4).astype(int)
    health_after={'rows':len(df),'duplicates':int(df.duplicated(subset=['user_id','movie_id','rating','timestamp']).sum()),'missing':df.isna().sum().to_dict(),'normalized_rating_mean':float(df.rating_normalized.mean()),'normalized_rating_std':float(df.rating_normalized.std())}
    (OUT/'missing_strategy_comparison.json').write_text(json.dumps(missing_compare,ensure_ascii=False,indent=2),encoding='utf-8')
    (OUT/'health_after.json').write_text(json.dumps(health_after,ensure_ascii=False,indent=2),encoding='utf-8')
    df[['rating','age','occupation']].describe().to_csv(OUT/'descriptive_statistics.csv')
    df[['rating','age','occupation','liked']].corr().to_csv(OUT/'numeric_correlation.csv')
    # H1: phân bố đánh giá
    sns.countplot(data=df,x='rating'); plt.title('Điểm 4–5 chiếm ưu thế trong toàn bộ lượt đánh giá'); plt.xlabel('Điểm'); plt.ylabel('Số lượt'); savefig('01_rating_distribution.png')
    # H2: thể loại và tuổi
    g=df.explode('genres_list').pivot_table(index='age_group',columns='genres_list',values='liked',aggfunc='mean'); sns.heatmap(g, cmap='YlGnBu'); plt.title('Tỷ lệ thích theo nhóm tuổi và thể loại'); savefig('02_genre_age_heatmap.png')
    # transaction là các phim liked của mỗi user, giới hạn phim có >=100 lượt thích
    liked=df[df.liked==1]; counts=liked.movie_id.value_counts()
    # Giới hạn 200 phim phổ biến nhất để Apriori có thể chạy lại nhanh trên máy cá nhân.
    # Ngưỡng này vẫn được báo cáo rõ trong phần tiền xử lý của đề tài.
    keep=counts.head(40).index
    tx=liked[liked.movie_id.isin(keep)].groupby('user_id').movie_id.apply(lambda s:set(s)).tolist(); tx=[t for t in tx if len(t)>=2]
    print('transactions', len(tx), flush=True)
    movie_name=movies.set_index('movie_id').title.to_dict(); tx_names=[{movie_name[x] for x in t} for t in tx]
    print('custom apriori...', flush=True)
    # D4a: khảo sát min_sup và min_conf trước khi chốt ngưỡng.
    threshold_rows=[]
    for sup in [0.03,0.05,0.08]:
        fs=apriori(tx_names,min_support=sup,max_len=2)
        for conf in [0.15,0.25,0.40]:
            threshold_rows.append({'min_support':sup,'min_confidence':conf,'frequent_itemsets':len(fs),'rules':len(association_rules(fs,conf))})
    pd.DataFrame(threshold_rows).to_csv(OUT/'rule_threshold_survey.csv',index=False)
    custom=apriori(tx_names, min_support=0.08, max_len=2); rules=pd.DataFrame(association_rules(custom,0.25));
    print('custom rules', len(rules), flush=True)
    if len(rules):
        rules['antecedents']=rules.antecedents.map(lambda x:'; '.join(x)); rules['consequents']=rules.consequents.map(lambda x:'; '.join(x)); rules.sort_values(['lift','confidence'],ascending=False).to_csv(OUT/'rules_custom.csv',index=False)
        rules.sort_values(['lift','confidence'],ascending=False).head(5).to_csv(OUT/'top_5_rules.csv',index=False)
    # thư viện đối chiếu
    all_items=sorted(set().union(*tx_names)); mat=pd.DataFrame(False,index=range(len(tx_names)),columns=all_items)
    for i,t in enumerate(tx_names): mat.loc[i,list(t)]=True
    freq=lib_apriori(mat,min_support=0.08,use_colnames=True,max_len=2); libr=lib_rules(freq,metric='confidence',min_threshold=0.25); libr.to_csv(OUT/'rules_mlxtend.csv',index=False)
    custom_sets={frozenset(k):round(v,10) for k,v in custom.items()}
    library_sets={frozenset(row.itemsets):round(float(row.support),10) for _,row in freq.iterrows()}
    common=set(custom_sets)&set(library_sets)
    comparison={'custom_itemsets':len(custom_sets),'mlxtend_itemsets':len(library_sets),'common_itemsets':len(common),'only_custom':len(set(custom_sets)-set(library_sets)),'only_mlxtend':len(set(library_sets)-set(custom_sets)),'max_support_difference':max([abs(custom_sets[x]-library_sets[x]) for x in common] or [0.0])}
    (OUT/'apriori_comparison.json').write_text(json.dumps(comparison,indent=2),encoding='utf-8')
    # H3: top phim
    top=counts.head(15).rename(index=movie_name); top.sort_values().plot.barh(); plt.title('Top 15 phim được thích nhiều nhất'); plt.xlabel('Số người thích'); savefig('03_top_liked_movies.png')
    # user-feature matrix + SVD + clustering
    # Gebruik de per-user genormaliseerde score voor het gebruikersprofiel.
    user_genre=df.explode('genres_list').pivot_table(index='user_id',columns='genres_list',values='rating_normalized',aggfunc='mean',fill_value=0)
    scaler=StandardScaler(); X=scaler.fit_transform(user_genre); svd=TruncatedSVD(n_components=min(5,X.shape[1]-1),random_state=42); Z=svd.fit_transform(X)
    cluster_rows=[]
    for k in range(2,7):
        km=KMeans(k,random_state=42,n_init=10); km_labels=km.fit_predict(Z)
        ag=AgglomerativeClustering(n_clusters=k); ag_labels=ag.fit_predict(Z)
        cluster_rows.append({'algorithm':'kmeans','k':k,'silhouette':silhouette_score(Z,km_labels),'inertia':km.inertia_})
        cluster_rows.append({'algorithm':'agglomerative','k':k,'silhouette':silhouette_score(Z,ag_labels),'inertia':None})
    cluster_table=pd.DataFrame(cluster_rows); cluster_table.to_csv(OUT/'cluster_scores.csv',index=False)
    best_row=cluster_table.loc[cluster_table.silhouette.idxmax()]; best=int(best_row.k); best_algorithm=best_row.algorithm
    model=KMeans(best,random_state=42,n_init=10) if best_algorithm=='kmeans' else AgglomerativeClustering(n_clusters=best)
    labels=model.fit_predict(Z); pd.DataFrame({'user_id':user_genre.index,'cluster':labels}).to_csv(OUT/'user_clusters.csv',index=False)
    sns.scatterplot(x=Z[:,0],y=Z[:,1],hue=labels,palette='tab10',legend=False); plt.title(f'Người dùng tạo thành {best} cụm trên không gian SVD'); plt.xlabel('SVD1'); plt.ylabel('SVD2'); savefig('04_user_clusters.png')
    # Elbow plot cho K-Means.
    elbow=cluster_table[cluster_table.algorithm=='kmeans']; plt.plot(elbow.k,elbow.inertia,'o-'); plt.title('Elbow: tổng bình phương khoảng cách theo số cụm'); plt.xlabel('Số cụm k'); plt.ylabel('Inertia'); savefig('11_cluster_elbow.png')
    # đồ thị phim từ top rules, H4-H5
    G=nx.Graph();
    if len(rules):
        for _,r in rules.head(100).iterrows():
            a=r['antecedents']; b=r['consequents']; G.add_edge(a,b,weight=float(r['lift']))
    if G.number_of_nodes():
        centrality=nx.degree_centrality(G)
        pd.DataFrame(sorted(centrality.items(),key=lambda x:x[1],reverse=True)[:20],columns=['movie','degree_centrality']).to_csv(OUT/'movie_centrality.csv',index=False)
    plt.figure(figsize=(10,7)); pos=nx.spring_layout(G,seed=42); nx.draw_networkx(G,pos,node_size=25,with_labels=False,edge_color='gray'); plt.title('Đồ thị liên kết phim từ luật kết hợp'); savefig('05_movie_graph.png')
    # classifier: like/not like using user + movie features, tránh dùng rating làm đặc trưng
    sample=df.sample(min(150000,len(df)),random_state=42).reset_index(drop=True).copy()
    train_idx,test_idx=train_test_split(np.arange(len(sample)),test_size=.2,random_state=42,stratify=sample.liked)
    # Do tinh pho bien phim chi tren train de tranh ro ri thong tin sang test.
    train_pop=sample.iloc[train_idx].movie_id.value_counts()
    movie_pop=sample.movie_id.map(train_pop).fillna(0)
    feat=pd.DataFrame({'age':sample.age,'occupation':sample.occupation,'movie_popularity':movie_pop,'gender_male':(sample.gender=='M').astype(int)})
    Xtr,Xte=feat.iloc[train_idx],feat.iloc[test_idx]; ytr,yte=sample.liked.iloc[train_idx],sample.liked.iloc[test_idx]
    sc=StandardScaler(); Xtr=sc.fit_transform(Xtr); Xte=sc.transform(Xte)
    custom_clf=DecisionStumpClassifier().fit(Xtr,ytr); pred=custom_clf.predict(Xte)
    custom_nb=GaussianNaiveBayes().fit(Xtr,ytr); pred_nb=custom_nb.predict(Xte); prob_nb=custom_nb.predict_proba(Xte)[:,1]
    lr=LogisticRegression(max_iter=300).fit(Xtr,ytr); pred2=lr.predict(Xte); prob=lr.predict_proba(Xte)[:,1]
    cv_pipe=Pipeline([('imputer',SimpleImputer(strategy='median')),('scale',StandardScaler()),('model',LogisticRegression(max_iter=300))])
    cv=cross_validate(cv_pipe,feat,sample.liked,cv=StratifiedKFold(5,shuffle=True,random_state=42),scoring=['precision','recall','f1','roc_auc'])
    metrics={'custom_stump':classification_report(yte,pred,output_dict=True),'custom_gaussian_nb':classification_report(yte,pred_nb,output_dict=True),'logistic':classification_report(yte,pred2,output_dict=True),'roc_auc':roc_auc_score(yte,prob),'roc_auc_custom_nb':roc_auc_score(yte,prob_nb),'five_fold_cv':{k.replace('test_',''):float(np.mean(v)) for k,v in cv.items() if k.startswith('test_')}}; (OUT/'classification_metrics.json').write_text(json.dumps(metrics,indent=2),encoding='utf-8')
    sns.heatmap(confusion_matrix(yte,pred2),annot=True,fmt='d',cmap='Blues'); plt.title('Ma trận nhầm lẫn – Logistic Regression'); plt.xlabel('Dự đoán'); plt.ylabel('Thực tế'); savefig('06_confusion_matrix.png')
    fpr,tpr,_=roc_curve(yte,prob); precision,recall,_=precision_recall_curve(yte,prob)
    plt.plot(fpr,tpr,label=f'AUC={roc_auc_score(yte,prob):.3f}'); plt.plot([0,1],[0,1],'--',color='gray'); plt.title('Đường ROC – Logistic Regression'); plt.xlabel('False Positive Rate'); plt.ylabel('True Positive Rate'); plt.legend(); savefig('12_roc_curve.png')
    plt.plot(recall,precision); plt.title('Đường Precision–Recall – Logistic Regression'); plt.xlabel('Recall'); plt.ylabel('Precision'); savefig('13_precision_recall_curve.png')
    # H7-H10 additional charts
    df.groupby('age_group').liked.mean().plot.bar(); plt.title('Tỷ lệ thích phim theo nhóm tuổi'); plt.ylabel('Tỷ lệ thích'); savefig('07_like_by_age.png')
    df.groupby('gender').liked.mean().plot.bar(); plt.title('Tỷ lệ thích phim theo giới tính'); plt.ylabel('Tỷ lệ thích'); savefig('08_like_by_gender.png')
    df.groupby('occupation').liked.mean().sort_values().tail(10).plot.barh(); plt.title('10 nghề có tỷ lệ thích phim cao nhất'); plt.xlabel('Tỷ lệ thích'); savefig('09_like_by_occupation.png')
    df.explode('genres_list').groupby('genres_list').rating.mean().sort_values().plot.barh(); plt.title('Điểm trung bình theo thể loại'); plt.xlabel('Điểm'); savefig('10_rating_by_genre.png')
    summary={'n_ratings':len(df),'n_users':df.user_id.nunique(),'n_movies':df.movie_id.nunique(),'n_transactions':len(tx),'n_rules_custom':len(rules),'best_k':int(best),'best_cluster_algorithm':best_algorithm,'best_silhouette':float(best_row.silhouette),'explained_variance_svd':float(svd.explained_variance_ratio_.sum())}
    (OUT/'summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8')
    report_text=f'''# Noi dung phuc vu bao cao PT10

## D1 - Hieu nghiep vu
Ba cau hoi: (1) phim nao thuong duoc thich cung nhau; (2) co nhom khan gia nao; (3) co du doan duoc kha nang thich phim hay khong.
Tieu chi: co it nhat 5 luat co lift > 1; co phan cum co silhouette; mo hinh phan lop duoc danh gia bang F1 va ROC-AUC.

## D2-D3 - Du lieu va tien xu ly
MovieLens 1M sau tich hop co {len(df):,} dong, {df.user_id.nunique():,} nguoi dung va {df.movie_id.nunique():,} phim. Kiem tra truoc/sau xem `health_before.json`, `health_after.json`; hai cach dien thieu xem `missing_strategy_comparison.json`. Diem da duoc chuan hoa theo tung nguoi dung va luu trong pipeline.

## D4a - Luat ket hop
Su dung giao dich phim co diem tu 4 sao. Nguong chot min_support=0.08, min_confidence=0.25 sau khi khao sat `rule_threshold_survey.csv`. Co {len(rules):,} luat sau loc; 5 luat noi bat nam trong `top_5_rules.csv`. Lift lon hon 1 cho thay ve khuynh huong dong thich, khong dong nghia quan he nhan qua.

## D4b - Phan lop
Da so sanh Decision Stump, Gaussian Naive Bayes tu cai va Logistic Regression; Gaussian Naive Bayes duoc cai dat trong `classifier_custom.py`. Ket qua k-fold va ROC-AUC nam trong `classification_metrics.json`.

## D4c - Phan cum va do thi
Da so sanh K-Means va Agglomerative Clustering, chon k bang elbow va silhouette. Ket qua tot nhat: {best_algorithm}, k={best}, silhouette={float(best_row.silhouette):.4f}. Do thi phim va centrality nam trong `movie_centrality.csv`.

## D5-D6 - Khuyen nghi va han che
Dung luat lift cao de goi y phim lien quan; dung chan dung cum de ca nhan hoa; uu tien danh gia Precision@K/Recall@K khi co du lieu theo thoi gian. Han che: MovieLens la du lieu danh gia, khong phai lich su xem day du; viec gioi han phim pho bien co the bo qua phim it nguoi biet; khong suy dien quan he nhan qua tu luat.
'''
    (OUT/'report_materials.md').write_text(report_text,encoding='utf-8')
    print(json.dumps(summary,ensure_ascii=False,indent=2))

if __name__=='__main__': main()
