"""aud.py: who watches {YT_CHANNEL} (YouTube Analytics, read only): countries, age, gender, device, traffic, watch time. Needs the sign-in of 1 Jan 2027 or later."""
import json,datetime as d; from google.oauth2.credentials import Credentials; from googleapiclient.discovery import build; from yt_api import CFG
c=json.load(open(CFG)); k=Credentials(None,refresh_token=c['refresh_token'],client_id=c['client_id'],client_secret=c['client_secret'],token_uri='https://oauth2.googleapis.com/token'); a=build('youtubeAnalytics','v2',credentials=k,cache_discovery=False)
def q(m,dim=None,sort=None,n=12,**x):
    try: return a.reports().query(ids='channel==MINE',startDate='2026-12-20',endDate=d.date.today().isoformat(),metrics=m,dimensions=dim,sort=sort,maxResults=n,**x).execute().get('rows',[])
    except Exception as e: return [repr(e)[:300]]
print('total',q('views,estimatedMinutesWatched,averageViewDuration,averageViewPercentage,subscribersGained'))
print('country',q('views,averageViewDuration,averageViewPercentage,subscribersGained','country','-views',15)); print('age/gender',q('viewerPercentage','ageGroup,gender')); print('device',q('views','deviceType','-views')); print('source',q('views','insightTrafficSourceType','-views'))
print('videos',q('views,averageViewPercentage,averageViewDuration,subscribersGained','video','-views',15))
