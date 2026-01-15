// 1. 필요한 도구들을 리액트 도구 상자에서 가져옵니다.
import React, { useEffect, useRef } from 'react';

function App() {
  // 2. 비디오 태그를 '가리킬' 포인터를 만듭니다. (HTML의 id와 비슷해요)
  // 처음에는 아무것도 가리키지 않으므로 null을 넣어둡니다.
  const videoRef = useRef(null);

  // 3. 화면이 처음 나타날 때(등장할 때) 자동으로 실행될 동작을 정의합니다.
  useEffect(() => {
    // 4. 비동기 함수(기다림이 필요한 작업)를 정의합니다.
    const getWebcam = async () => {
      try {
        // 5. 브라우저에게 "카메라 권한 좀 줄래?"라고 물어보고 영상 데이터를 가져옵니다.
        // 이 과정은 시간이 걸리므로 'await'를 붙여서 기다려줍니다.
        const stream = await navigator.mediaDevices.getUserMedia({
          video: true, // 영상은 켜고
          audio: false // 마이크는 일단 끕니다
        });

        // 6. 가져온 영상 데이터(stream)를 아까 만든 포인터(videoRef)가 가리키는 태그에 연결합니다.
        if (videoRef.current) {
          videoRef.current.srcObject = stream;
        }
      } catch (err) {
        // 7. 만약 카메라가 없거나 권한을 거절당하면 에러를 출력합니다.
        console.error("카메라를 찾을 수 없어요!", err);
      }
    };

    // 정의한 함수를 실제로 실행합니다.
    getWebcam();
  }, []); // []는 "화면이 처음 켜질 때 딱 한 번만 실행하라"는 뜻입니다.

  // 8. 실제로 눈에 보일 화면(HTML)을 그립니다.
  return (
    <div style={{ textAlign: 'center', marginTop: '50px' }}>
      <h1>WebRTC 로컬 카메라 테스트</h1>
      
      {/* videoRef 포인터를 이 태그에 꽂아줍니다. */}
      {/* autoPlay: 자동으로 재생, playsInline: 전체화면 방지 */}
      <video 
        ref={videoRef} 
        autoPlay 
        playsInline 
        style={{ width: '600px', borderRadius: '10px', backgroundColor: 'black' }} 
      />
    </div>
  );
}

export default App;