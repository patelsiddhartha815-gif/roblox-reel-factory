cd /d {ROOT}\apps\qwen-tts
{ROOT}\apps\voice-local\env\Scripts\python.exe -X utf8 sam.py pick %1 > sam\%1.pick.txt 2>&1
echo PICK END >> sam\%1.pick.txt
