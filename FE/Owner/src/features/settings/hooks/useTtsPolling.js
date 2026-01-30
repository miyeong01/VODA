import { useState, useRef, useEffect } from 'react';
import { getTtsStatus } from '../api/getTtsStatus';

/**
 * TTS 음성 생성 상태를 폴링하는 커스텀 훅
 * @param {number} selectedStoreId - 선택된 점포 ID
 * @returns {Object} TTS 관련 상태 및 함수들
 */
export const useTtsPolling = (selectedStoreId) => {
    const [isTtsLoading, setIsTtsLoading] = useState(false);
    const [ttsUrls, setTtsUrls] = useState({
        greetingVoiceUrl: null,
        suspiciousVoiceUrl: null,
        longTermStayVoiceUrl: null,
    });
    const ttsPollingRef = useRef(null);

    // TTS 폴링 시작 함수
    const startTtsPolling = () => {
        console.log('startTtsPolling 호출됨, storeId:', selectedStoreId);
        setIsTtsLoading(true);
        let pollCount = 0;
        const maxPolls = 15; // 최대 15번 (약 30초)

        const pollTtsStatus = async () => {
            try {
                const ttsResponse = await getTtsStatus(selectedStoreId);
                const { greetingVoiceUrl, suspiciousVoiceUrl, longTermStayVoiceUrl } = ttsResponse.data;

                // URL이 모두 있으면 완료
                if (greetingVoiceUrl && suspiciousVoiceUrl && longTermStayVoiceUrl) {
                    console.log('TTS 생성 완료:', ttsResponse.data);
                    setTtsUrls({ greetingVoiceUrl, suspiciousVoiceUrl, longTermStayVoiceUrl });
                    setIsTtsLoading(false);
                    ttsPollingRef.current = null;
                } else if (pollCount < maxPolls) {
                    // URL이 null이면 2초 후 재요청
                    pollCount++;
                    console.log(`TTS 생성 중... (${pollCount}/${maxPolls})`);
                    ttsPollingRef.current = setTimeout(pollTtsStatus, 2000);
                } else {
                    // 최대 횟수 초과 - 사용자에게 명확한 피드백 제공
                    console.log('TTS 생성 타임아웃');
                    setIsTtsLoading(false);
                    ttsPollingRef.current = null;
                    alert('음성 생성에 실패했습니다. 잠시 후 다시 시도해주세요.');
                }
            } catch (error) {
                console.error('TTS 상태 조회 실패:', error);
                setIsTtsLoading(false);
                ttsPollingRef.current = null;
                alert('음성 상태 조회에 실패했습니다.');
            }
        };

        // 2초 후 첫 조회 시작 (비동기 TTS 생성 시간 확보)
        ttsPollingRef.current = setTimeout(pollTtsStatus, 2000);
    };

    // 컴포넌트 마운트 시 TTS 상태 확인
    useEffect(() => {
        if (selectedStoreId) {
            const fetchInitialTtsStatus = async () => {
                try {
                    const ttsResponse = await getTtsStatus(selectedStoreId);
                    const { greetingVoiceUrl, suspiciousVoiceUrl, longTermStayVoiceUrl } = ttsResponse.data;

                    if (greetingVoiceUrl || suspiciousVoiceUrl || longTermStayVoiceUrl) {
                        setTtsUrls({ greetingVoiceUrl, suspiciousVoiceUrl, longTermStayVoiceUrl });
                    }
                } catch (error) {
                    console.error('초기 TTS 상태 조회 실패:', error);
                }
            };

            fetchInitialTtsStatus();
        }

        // 컴포넌트 언마운트 시 폴링 정리
        return () => {
            if (ttsPollingRef.current) {
                clearTimeout(ttsPollingRef.current);
                ttsPollingRef.current = null;
            }
        };
    }, [selectedStoreId]);

    return {
        isTtsLoading,
        ttsUrls,
        startTtsPolling,
    };
};
