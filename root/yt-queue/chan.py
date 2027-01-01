import yt_api as y
s=y.service(); c=s.channels().list(part='snippet,statistics,contentDetails,status',mine=True).execute()['items'][0]
print(c['snippet']['title'],c['snippet']['publishedAt'],c['statistics'],c['status'].get('longUploadsStatus'))
u=c['contentDetails']['relatedPlaylists']['uploads']; ids=[]; t=None
while True:
    r=s.playlistItems().list(part='contentDetails',playlistId=u,maxResults=50,pageToken=t).execute(); ids+=[i['contentDetails']['videoId'] for i in r['items']]; t=r.get('nextPageToken')
    if not t: break
V=[]
for k in range(0,len(ids),50): V+=s.videos().list(part='snippet,status,statistics,contentDetails',id=','.join(ids[k:k+50])).execute()['items']
P=[v for v in V if v['status']['privacyStatus']=='public']; print(len(V),'videos',len(P),'public',sum(int(v['statistics'].get('viewCount',0)) for v in P),'views')
for v in P: print(v['snippet']['publishedAt'][:16],v['statistics'].get('viewCount'),v['statistics'].get('likeCount'),v['contentDetails']['duration'],v['snippet']['title'][:70])
