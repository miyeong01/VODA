import { useState, useEffect } from 'react';
import { useUpdateStoreSettings } from '@/features/store';

/**
 * 점포 설정 폼 상태 및 저장 로직을 관리하는 커스텀 훅
 * @param {number} selectedStoreId - 선택된 점포 ID
 * @param {Object} storeSettingsData - 점포 설정 데이터
 * @param {Function} startTtsPolling - TTS 폴링 시작 함수
 * @returns {Object} 설정 폼 관련 상태 및 함수들
 */
export const useSettingsForm = (selectedStoreId, storeSettingsData, startTtsPolling) => {
    // 메시지 설정
    const [greeting, setGreeting] = useState('');
    const [suspiciousMessage, setSuspiciousMessage] = useState('');
    const [longStayMessage, setLongStayMessage] = useState('');

    // 토글 설정
    const [isCallEnabled, setIsCallEnabled] = useState(false);
    const [isAlarmEnabled, setIsAlarmEnabled] = useState(true);

    // 시간 설정
    const [callStartTime, setCallStartTime] = useState('09:00');
    const [callEndTime, setCallEndTime] = useState('22:00');

    // 점포 설정 수정 API
    const { mutate: updateSettings, isPending: isUpdating } = useUpdateStoreSettings();

    // 유효한 시간 형식(HH:mm)인지 검증
    const isValidTimeFormat = (time) => {
        if (!time || typeof time !== 'string') return false;
        const timeRegex = /^([01]\d|2[0-3]):([0-5]\d)$/;
        return timeRegex.test(time) && time !== '00:00';
    };

    // 점포 변경 시 localStorage에서 시간 설정 로드
    useEffect(() => {
        if (selectedStoreId) {
            const storedStartTime = localStorage.getItem(`store_${selectedStoreId}_callStartTime`);
            const storedEndTime = localStorage.getItem(`store_${selectedStoreId}_callEndTime`);
            if (storedStartTime) setCallStartTime(storedStartTime);
            if (storedEndTime) setCallEndTime(storedEndTime);
        }
    }, [selectedStoreId]);

    // API 데이터로 상태 초기화
    useEffect(() => {
        if (storeSettingsData?.currentStore) {
            const { currentStore } = storeSettingsData;
            setGreeting(currentStore.greetingMsg || '');
            setSuspiciousMessage(currentStore.suspiciousMsg || '');
            setLongStayMessage(currentStore.longTermStayMsg || '');
            setIsAlarmEnabled(currentStore.enableRealtimeAlarm ?? true);
            setIsCallEnabled(currentStore.enableCustomerCall ?? false);
            // API 응답이 유효하면 사용, 아니면 localStorage 값 유지
            if (isValidTimeFormat(currentStore.callStartTime)) {
                setCallStartTime(currentStore.callStartTime);
            }
            if (isValidTimeFormat(currentStore.callEndTime)) {
                setCallEndTime(currentStore.callEndTime);
            }
        }
    }, [storeSettingsData]);

    // 설정 저장 핸들러
    const handleSave = () => {
        if (!selectedStoreId) {
            alert('점포를 선택해주세요.');
            return;
        }

        // 수정된 설정 데이터 (API 명세서 필드명에 맞춤)
        const settingsData = {
            name: storeSettingsData?.currentStore?.name,
            location: storeSettingsData?.currentStore?.location,
            greetingMsg: greeting,
            suspiciousMsg: suspiciousMessage,
            longTermStayMsg: longStayMessage,
            enableRealtimeAlarm: isAlarmEnabled,
            enableCustomerCall: isCallEnabled,
            callStartTime: callStartTime,
            callEndTime: callEndTime,
        };

        updateSettings(
            { storeId: selectedStoreId, settingsData },
            {
                onSuccess: (data) => {
                    // 시간 설정을 localStorage에 저장 (백엔드 응답과 관계없이 유지)
                    localStorage.setItem(`store_${selectedStoreId}_callStartTime`, callStartTime);
                    localStorage.setItem(`store_${selectedStoreId}_callEndTime`, callEndTime);
                    alert('설정이 수정되었습니다.');
                    console.log('설정 수정 성공:', data);

                    // TTS 폴링 시작
                    startTtsPolling();
                },
                onError: (error) => {
                    alert('설정 수정에 실패했습니다.');
                    console.error('설정 수정 실패:', error);
                },
            }
        );
    };

    return {
        // 메시지 설정
        greeting,
        setGreeting,
        suspiciousMessage,
        setSuspiciousMessage,
        longStayMessage,
        setLongStayMessage,
        // 토글 설정
        isCallEnabled,
        setIsCallEnabled,
        isAlarmEnabled,
        setIsAlarmEnabled,
        // 시간 설정
        callStartTime,
        setCallStartTime,
        callEndTime,
        setCallEndTime,
        // 저장 핸들러
        handleSave,
        isUpdating,
    };
};
