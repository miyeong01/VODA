
## 2026-01-26

## file
### lib/openviduBidirectional.js

### content


    위험 : 브라우저가 고장나거나 탭이 의도치 않게 닫혔을 경우 고스트 오디어가 발생할수 있음. 

    대처 : In OpenVidu, session.subscribe(stream, targetElement) can actually take an undefined or a hidden div. Your manual cleanup in disconnect() is excellent and prevents memory leaks.
<br>
    
    위험 : 클릭시 OpenVidu() 인스턴스가 중복 생성 될 수 있다.
    
    대처 : Since you have this.connectionState = 'connecting', you should add a check at the very beginning of connect(): if (this.connectionState === 'connecting') return;