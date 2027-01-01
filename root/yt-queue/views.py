"""views.py <video id>..: views, likes, comments, privacy (read only)"""
import sys,time,yt_api as y
for i in y.service().videos().list(part='status,statistics,snippet',id=','.join(sys.argv[1:])).execute()['items']: s=i['statistics']; print(time.strftime('%H:%M'),i['id'],s.get('viewCount'),'views',s.get('likeCount'),'likes',s.get('commentCount'),'comments',i['status']['privacyStatus'],i['snippet']['title'][:60])
