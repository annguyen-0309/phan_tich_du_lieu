from pathlib import Path
from zipfile import ZipFile
import json
from itertools import combinations
import matplotlib.pyplot as plt
import seaborn as sns
import networkx as nx
import numpy as np
import pandas as pd
import streamlit as st
from sklearn.cluster import KMeans
from sklearn.decomposition import TruncatedSVD
from sklearn.preprocessing import StandardScaler

ROOT=Path(__file__).resolve().parents[1]; OUT=ROOT/'outputs'; FIG=OUT/'figures'
st.set_page_config(page_title='PT10 MovieLens',layout='wide')
st.title('PT10 - Phân tích hành vi xem phim và gợi ý')
if not (OUT/'summary.json').exists(): st.warning('Hãy chạy pipeline trước.'); st.stop()

@st.cache_data
def load_data():
    with ZipFile(ROOT/'data/raw/ml-1m.zip') as z:
        with z.open('ml-1m/ratings.dat') as h: ratings=pd.read_csv(h,sep='::',engine='python',names=['user_id','movie_id','rating','timestamp'])
        with z.open('ml-1m/users.dat') as h: users=pd.read_csv(h,sep='::',engine='python',names=['user_id','gender','age','occupation','zip_code'],encoding='latin-1')
        with z.open('ml-1m/movies.dat') as h: movies=pd.read_csv(h,sep='::',engine='python',names=['movie_id','title','genres'],encoding='latin-1')
    return ratings.merge(users,on='user_id').merge(movies,on='movie_id')

s=json.loads((OUT/'summary.json').read_text(encoding='utf-8')); data=load_data()
data['age_group']=pd.cut(data.age,[0,17,25,35,45,56,100],labels=['1-17','18-24','25-34','35-44','45-55','56+'])
st.sidebar.header('Bộ lọc'); gender=st.sidebar.selectbox('Giới tính',['Tất cả','Nam','Nữ']); age=st.sidebar.selectbox('Nhóm tuổi',['Tất cả']+list(data.age_group.cat.categories.astype(str)))
filtered=data.copy()
if gender!='Tất cả': filtered=filtered[filtered.gender==('M' if gender=='Nam' else 'F')]
if age!='Tất cả': filtered=filtered[filtered.age_group.astype(str)==age]
cols=st.columns(5)
for c,(value,label) in zip(cols,[(filtered.user_id.nunique(),'Người dùng'),(filtered.movie_id.nunique(),'Phim'),(len(filtered),'Lượt đánh giá'),(s['n_rules_custom'],'Luật'),(s['best_k'],'Số cụm')]): c.metric(label,value)
st.caption(f'Phạm vi đang lọc: {len(filtered):,} lượt đánh giá')
filtered=filtered.copy(); filtered['liked']=(filtered.rating>=4).astype(int); filtered['genre_list']=filtered.genres.str.split('|')
top_filtered=(filtered[filtered.liked==1].groupby('movie_id').size().sort_values(ascending=False).head(15).rename('so_nguoi_thich').to_frame())
top_filtered['title']=top_filtered.index.map(data.drop_duplicates('movie_id').set_index('movie_id').title)
genre_filtered=(filtered.explode('genre_list').groupby('genre_list').liked.mean().sort_values(ascending=False).head(15).rename('ty_le_thich').to_frame())
c1,c2=st.columns(2)
with c1:
    st.subheader('Top phim theo bộ lọc')
    st.bar_chart(top_filtered.set_index('title')['so_nguoi_thich'])
with c2:
    st.subheader('Thể loại theo bộ lọc')
    st.bar_chart(genre_filtered)
rating_filtered=filtered.groupby('rating').size().reindex([1,2,3,4,5],fill_value=0).rename('so_luot_danh_gia')
st.subheader('Phân bố điểm theo bộ lọc')
st.bar_chart(rating_filtered)
st.subheader('Tỷ lệ thích theo giới tính trong bộ lọc')
like_gender=filtered.groupby('gender').liked.mean().rename('ty_le_thich')
st.bar_chart(like_gender)
st.info('Tất cả biểu đồ trong dashboard đều được tính lại theo bộ lọc hiện tại.')

# Heatmap dong theo nhom tuoi va the loai trong pham vi loc.
st.subheader('Heatmap thể loại - nhóm tuổi theo bộ lọc')
heat=filtered.explode('genre_list').pivot_table(index='age_group',columns='genre_list',values='liked',aggfunc='mean')
if not heat.empty:
    fig,ax=plt.subplots(figsize=(12,4)); sns.heatmap(heat,ax=ax,cmap='YlGnBu',vmin=0,vmax=1); ax.set_xlabel('Thể loại'); ax.set_ylabel('Nhóm tuổi'); st.pyplot(fig); plt.close(fig)

# Do thi dong: canh la so nguoi cung thich hai phim trong bo loc.
st.subheader('Đồ thị phim theo bộ lọc')
liked_filtered=filtered[filtered.liked==1]
popular=liked_filtered.movie_id.value_counts().head(30).index
graph=nx.Graph(); names=data.drop_duplicates('movie_id').set_index('movie_id').title.to_dict()
for _,group in liked_filtered[liked_filtered.movie_id.isin(popular)].groupby('user_id'):
    items=list(group.movie_id.unique())
    for a,b in combinations(items,2):
        if graph.has_edge(a,b): graph[a][b]['weight']+=1
        else: graph.add_edge(a,b,weight=1)
graph=nx.Graph((u,v,d) for u,v,d in graph.edges(data=True) if d['weight']>=3)
if graph.number_of_edges():
    fig,ax=plt.subplots(figsize=(10,6)); pos=nx.spring_layout(graph,seed=42)
    sizes=[250+100*graph.degree(n) for n in graph.nodes()]; nx.draw_networkx(graph,pos,ax=ax,node_size=sizes,with_labels=False,edge_color='gray')
    ax.set_title('Cạnh = số người cùng thích hai phim'); ax.axis('off'); st.pyplot(fig); plt.close(fig)
else: st.info('Chưa đủ dữ liệu trong bộ lọc để tạo đồ thị.')

# Phan cum dong theo ho so the loai cua nguoi dung trong pham vi loc.
st.subheader('Phân cụm người dùng theo bộ lọc')
profile=filtered.explode('genre_list').pivot_table(index='user_id',columns='genre_list',values='liked',aggfunc='mean',fill_value=0)
if len(profile)>=10 and profile.shape[1]>=2:
    z=TruncatedSVD(n_components=2,random_state=42).fit_transform(StandardScaler().fit_transform(profile))
    labels=KMeans(n_clusters=min(3,len(profile)),random_state=42,n_init=10).fit_predict(z)
    fig,ax=plt.subplots(figsize=(8,5)); ax.scatter(z[:,0],z[:,1],c=labels,cmap='tab10',s=12); ax.set_xlabel('Thành phần 1'); ax.set_ylabel('Thành phần 2'); st.pyplot(fig); plt.close(fig)
else: st.info('Chưa đủ người dùng trong bộ lọc để phân cụm.')

st.subheader('Luật gợi ý trong pipeline')
rules=pd.read_csv(OUT/'rules_custom.csv') if (OUT/'rules_custom.csv').exists() else pd.DataFrame(); st.dataframe(rules.head(20),use_container_width=True)
