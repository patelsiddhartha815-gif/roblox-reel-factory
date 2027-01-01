"""yt_api.py: thin YouTube Data API v3 helper for {BRAND}.
Config in %USERPROFILE%\\.polyframe\\yt.json: {client_id, client_secret, refresh_token, channel_title?}.
Build it once with yt_oauth.py (one browser sign-in). Nothing here prints secrets."""
import os,json,datetime as dt
CFG=os.path.join(os.path.expanduser('~'),'.polyframe','yt.json')
SCOPES=['https://www.googleapis.com/auth/youtube.upload','https://www.googleapis.com/auth/youtube.readonly','https://www.googleapis.com/auth/youtube.force-ssl']
def cfg():
    return json.load(open(CFG,encoding='utf-8'))
def service(c=None):
    from google.oauth2.credentials import Credentials
    from googleapiclient.discovery import build
    c=c or cfg()
    cr=Credentials(None,refresh_token=c['refresh_token'],client_id=c['client_id'],
                   client_secret=c['client_secret'],token_uri='https://oauth2.googleapis.com/token',scopes=SCOPES)
    return build('youtube','v3',credentials=cr,cache_discovery=False)
def ist_to_utc(s):
    """'YYYY-MM-DD HH:MM' in IST -> RFC3339 UTC 'Z'."""
    d=dt.datetime.strptime(s,'%Y-%m-%d %H:%M')-dt.timedelta(hours=5,minutes=30)
    return d.strftime('%Y-%m-%dT%H:%M:%S.000Z')
def upload(path,title,description,tags,publish_at_ist=None,privacy='public',made_for_kids=False):
    """Resumable upload. If publish_at_ist given, video goes private now and YouTube makes it public at that IST time."""
    from googleapiclient.http import MediaFileUpload
    from googleapiclient.errors import HttpError
    yt=service()
    status={'selfDeclaredMadeForKids':made_for_kids}
    if publish_at_ist:
        status['privacyStatus']='private'; status['publishAt']=ist_to_utc(publish_at_ist)
    else:
        status['privacyStatus']=privacy
    body={'snippet':{'title':title[:100],'description':description,'tags':tags,'categoryId':'24'},'status':status}
    media=MediaFileUpload(path,chunksize=4*1024*1024,resumable=True,mimetype='video/mp4')
    req=yt.videos().insert(part='snippet,status',body=body,media_body=media)
    resp=None
    while resp is None:
        _,resp=req.next_chunk(num_retries=8)   # 28 Dec: the Wi-Fi drops for a minute now and then; the resumable upload goes on, no second video
    return resp   # has id, status.privacyStatus, status.publishAt
