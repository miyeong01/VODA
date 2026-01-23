import { useState } from 'react';
import { MessageInput, ToggleSwitch, TimeSelector } from '@/features/settings';
import { useCreateStore } from '../../hooks/useCreateStore';
import './StoreRegistrationForm.css';

function StoreRegistrationForm({ onSuccess, onCancel }) {
  // 필수 필드
  const [name, setName] = useState('');
  const [location, setLocation] = useState('');

  // 선택 필드
  const [greetingMsg, setGreetingMsg] = useState('');
  const [suspiciousMsg, setSuspiciousMsg] = useState('');
  const [longTermStayMsg, setLongTermStayMsg] = useState('');

  // 토글 설정
  const [enableRealtimeAlarm, setEnableRealtimeAlarm] = useState(true);
  const [enableCustomerCall, setEnableCustomerCall] = useState(false);

  // 시간 설정
  const [callStartTime, setCallStartTime] = useState('09:00');
  const [callEndTime, setCallEndTime] = useState('18:00');

  const { mutate: createStore, isPending } = useCreateStore();

  const handleSubmit = (e) => {
    e.preventDefault();

    // 필수 필드 검증
    if (!name.trim()) {
      alert('점포명을 입력해주세요.');
      return;
    }
    if (!location.trim()) {
      alert('점포 위치를 입력해주세요.');
      return;
    }

    // API 요청 데이터 구성
    const storeData = {
      name: name.trim(),
      location: location.trim(),
      enableRealtimeAlarm,
      enableCustomerCall,
    };

    // 선택 필드 추가 (값이 있을 때만)
    if (greetingMsg.trim()) {
      storeData.greetingMsg = greetingMsg.trim();
    }
    if (suspiciousMsg.trim()) {
      storeData.suspiciousMsg = suspiciousMsg.trim();
    }
    if (longTermStayMsg.trim()) {
      storeData.longTermStayMsg = longTermStayMsg.trim();
    }

    // 고객 호출이 활성화된 경우 시간 추가
    if (enableCustomerCall) {
      storeData.callStartTime = callStartTime;
      storeData.callEndTime = callEndTime;
    }

    // API 호출
    createStore(storeData, {
      onSuccess: (data) => {
        alert('점포가 성공적으로 등록되었습니다.');
        onSuccess?.(data);
      },
      onError: (error) => {
        const message = error.response?.data?.message || '점포 등록에 실패했습니다.';
        alert(message);
      },
    });
  };

  return (
    <div className="store-registration-form">
      <h2 className="form-title">점포 등록</h2>

      <form onSubmit={handleSubmit}>
        {/* 필수 정보 */}
        <section className="form-section">
          <h3 className="section-title">기본 정보</h3>
          <MessageInput
            label="점포명 *"
            value={name}
            onChange={setName}
            placeholder="VODA 무인편의점 역삼점"
          />
          <MessageInput
            label="점포 위치 *"
            value={location}
            onChange={setLocation}
            placeholder="서울특별시 강남구 테헤란로 212"
          />
        </section>

        {/* 메시지 설정 */}
        <section className="form-section">
          <h3 className="section-title">메시지 설정</h3>
          <MessageInput
            label="입장 인사말"
            value={greetingMsg}
            onChange={setGreetingMsg}
            placeholder="어서오세요 고객님!"
          />
          <MessageInput
            label="의심 행동 경고"
            value={suspiciousMsg}
            onChange={setSuspiciousMsg}
            placeholder="의심 행동이 감지되었습니다."
          />
          <MessageInput
            label="장기 체류 경고"
            value={longTermStayMsg}
            onChange={setLongTermStayMsg}
            placeholder="장기 체류가 감지되었습니다."
          />
        </section>

        {/* 실시간 알림 설정 */}
        <section className="form-section">
          <ToggleSwitch
            label="실시간 알림 활성화"
            checked={enableRealtimeAlarm}
            onChange={setEnableRealtimeAlarm}
          />
          <p className="settings-description">
            절도 의심 이벤트 발생 시 실시간으로 알림을 받습니다.
          </p>
        </section>

        {/* 고객 호출 설정 */}
        <section className="form-section">
          <div className="toggle-row">
            <ToggleSwitch
              label="고객 호출 활성화"
              checked={enableCustomerCall}
              onChange={setEnableCustomerCall}
            />
            {enableCustomerCall && (
              <TimeSelector
                label=""
                startTime={callStartTime}
                endTime={callEndTime}
                onStartChange={setCallStartTime}
                onEndChange={setCallEndTime}
              />
            )}
          </div>
          <p className="settings-description">
            활성화된 시간대에 키오스크를 통해 고객이 점주에게 통화를 요청할 수 있습니다.
          </p>
        </section>

        {/* 버튼 */}
        <div className="form-actions">
          {onCancel && (
            <button type="button" className="btn-cancel" onClick={onCancel}>
              취소
            </button>
          )}
          <button type="submit" className="btn-submit" disabled={isPending}>
            {isPending ? '등록 중...' : '등록하기'}
          </button>
        </div>
      </form>
    </div>
  );
}

export default StoreRegistrationForm;
