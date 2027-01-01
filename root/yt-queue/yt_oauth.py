"""yt_oauth.py <client_secret.json>: one-time YouTube sign-in. Opens a browser; the owner signs in with the
{BRAND} YouTube channel's Google account and approves. Writes refresh token to %USERPROFILE%\\.polyframe\\yt.json.
Run again any time the token stops working. Needs the OAuth consent screen set to 'In production' so the
refresh token does not expire in 7 days."""
import sys,os,json
from google_auth_oauthlib.flow import InstalledAppFlow
from yt_api import SCOPES,CFG
SCOPES=SCOPES+['https://www.googleapis.com/auth/yt-analytics.readonly']      # 1 Jan 2027: countries, age, watch time (read only). yt_api keeps its own list, so the daily upload works with or without it
cs=sys.argv[1] if len(sys.argv)>1 else os.path.join(os.path.dirname(os.path.abspath(__file__)),'client_secret.json')
if not os.path.exists(cs):
    print('client_secret.json not found at',cs); sys.exit(1)
flow=InstalledAppFlow.from_client_secrets_file(cs,SCOPES)
import os as _o; _o.environ['OAUTHLIB_RELAX_TOKEN_SCOPE']='1'
creds=flow.run_local_server(port=0,access_type='offline',prompt='consent')
if not creds.refresh_token:
    print('no refresh_token returned - revoke access and retry with a fresh consent'); sys.exit(2)
data=json.load(open(cs,encoding='utf-8')); k=data.get('installed') or data.get('web')
os.makedirs(os.path.dirname(CFG),exist_ok=True)
json.dump({'client_id':k['client_id'],'client_secret':k['client_secret'],'refresh_token':creds.refresh_token},
          open(CFG,'w'),indent=1)
print('saved',CFG)
# quick identity check
try:
    from yt_api import service
    ch=service().channels().list(part='snippet',mine=True).execute()['items'][0]['snippet']['title']
    print('signed in as channel:',ch)
except Exception as e:
    print('saved, but channel check failed:',repr(e)[:160])
