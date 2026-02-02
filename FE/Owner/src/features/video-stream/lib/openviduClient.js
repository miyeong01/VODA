import { OpenVidu } from 'openvidu-browser';

let OV = null;

export const createOpenVidu = () => {
  OV = new OpenVidu();
  return OV;
};

export const getOpenVidu = () => OV;

export const initSession = () => {
  if (!OV) {
    OV = new OpenVidu();
  }
  return OV.initSession();
};

export const connectSession = async (session, token, callbacks = {}) => {
  const { onStreamCreated, onStreamDestroyed, onException } = callbacks;

  session.on('streamCreated', (event) => {
    const subscriber = session.subscribe(event.stream, undefined);
    const rawData = event.stream.connection.data;
    const name = parseConnectionData(rawData);
    console.log('[OpenVidu] 스트림 수신 - raw:', rawData, '/ parsed name:', name);
    onStreamCreated?.({ streamManager: subscriber, name });
  });

  session.on('streamDestroyed', (event) => {
    onStreamDestroyed?.(event.stream.streamId);
  });

  session.on('exception', (exception) => {
    onException?.(exception);
  });

  await session.connect(token);
  return session;
};

export const disconnectSession = (session) => {
  if (session) {
    session.disconnect();
  }
};

const parseConnectionData = (data) => {
  if (!data) return '알 수 없음';

  try {
    // OpenVidu는 clientData와 serverData를 %/% 로 구분
    // 예: {"clientData":"CAM1"}%/%{"cameraRole":"UNKNOWN"}
    const clientPart = data.split('%/%')[0];
    const parsed = JSON.parse(clientPart);

    // clientData 필드에서 값 추출
    if (parsed.clientData) {
      // clientData가 JSON 문자열인 경우 (예: "{\"name\":\"CAM1\"}")
      if (typeof parsed.clientData === 'string') {
        try {
          const innerParsed = JSON.parse(parsed.clientData);
          return innerParsed.cameraRole || innerParsed.name || parsed.clientData;
        } catch {
          // JSON이 아닌 단순 문자열이면 그대로 반환 (예: "CAM1")
          return parsed.clientData;
        }
      }
      // clientData가 객체인 경우
      if (typeof parsed.clientData === 'object') {
        return parsed.clientData.cameraRole || parsed.clientData.name || '알 수 없음';
      }
    }

    return parsed.cameraRole || parsed.name || '알 수 없음';
  } catch {
    return data || '알 수 없음';
  }
};
