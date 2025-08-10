import cv2
import time
import numpy as np
import HandTrackingModule as htm
import math
from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume
from comtypes import CLSCTX_ALL


########################################
wCam,hCam = 380,280
########################################


cap=cv2.VideoCapture(0)
cap.set(3,wCam)
cap.set(4,hCam)
pTime=0
vol=0
volBar=300
volPer=0

detector=htm.handsDetector(detectionCon=0.8)


devices = AudioUtilities.GetSpeakers()
interface = devices.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
volume = interface.QueryInterface(IAudioEndpointVolume)

# print(f"Audio output: {devices.FriendlyName}")
# print(f"- Muted: {bool(volume.GetMute())}")
# print(f"- Volume level: {volume.GetMasterVolumeLevel()} dB")
volRange = volume.GetVolumeRange()
volume.SetMasterVolumeLevel(-5.0, None)
minVol=volRange[0]
maxVol=volRange[1]

while True:
    success,img=cap.read()
    img=detector.findHand(img)
    lmlist=detector.findPosition(img,draw=False)
    if len(lmlist)!=0:
        # print(lmlist[4],lmlist[5])

        x1,y1=lmlist[4][1],lmlist[4][2]
        x2,y2=lmlist[8][1],lmlist[8][2]
        cx,cy=int((x1+x2)/2),int((y1+y2)/2)

        cv2.line(img, (x1, y1), (x2, y2), (255, 0, 0), 3)
        cv2.circle(img,(cx,cy),5,(255,0,0),cv2.FILLED)
        cv2.circle(img,(x1,y1),5,(255,0,0),cv2.FILLED)
        cv2.circle(img,(x2,y2),5,(255,0,0),cv2.FILLED)

        length=math.hypot(x2-x1,y2-y1)


        #Hand range was 50 to 300
        #Volume range is -65 to 0

        vol=np.interp(length,[50,200],[minVol,maxVol])
        volBar = np.interp(length, [50, 200], [300, 150])
        volPer = np.interp(length, [50, 200], [0, 100])
        print(length,int(vol))
        volume.SetMasterVolumeLevel(vol,None)

        if length<50:
            cv2.circle(img, (cx, cy), 5, (0, 255, 0), cv2.FILLED)

    cv2.rectangle(img,(50,150),(85,300),(255,255,255),3)
    cv2.rectangle(img,(50,int(volBar)),(85,300),(255,0,0),cv2.FILLED)
    cv2.putText(img, f'{int(volPer)}%', (40, int(volBar)-10), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 0), 2)

    cTime=time.time()
    fps=1/(cTime-pTime)
    pTime=cTime

    cv2.putText(img,f'FPS:{int(fps)}',(40,70),cv2.FONT_HERSHEY_SIMPLEX,1,(0,0,0),2)

    cv2.imshow('Video',img)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break