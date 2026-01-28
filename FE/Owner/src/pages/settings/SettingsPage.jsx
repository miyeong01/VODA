import { useState, useEffect, useRef } from 'react';
import { useLocation, useNavigate } from 'react-router-dom';
import Header from '@/widgets/header/ui/Header';
import Sidebar from '@/widgets/sidebar/ui/Sidebar';
import {
  StoreCard,
  MessageInput,
  ToggleSwitch,
  TimeSelector,
  CameraNameEditModal,
  CameraRegistrationModal,
} from '@/features/settings';
import {
  StoreRegistrationModal,
  useGetStoreSettings,
  useUpdateStoreSettings,
  useDeleteStore,
  useSelectedStore,
} from '@/features/store';
import { useGetCameraList } from '@/features/camera';
import { CameraTab, CameraCard } from '@/shared/ui';
import { updateCameraName, createCamera, deleteCamera } from '@/features/camera/api/cameraApi';
import { getTtsStatus } from '@/features/settings/api/getTtsStatus';
import './SettingsPage.css';

function SettingsPage() {
  const location = useLocation();
  const navigate = useNavigate();

  // URL 경로에 따라 활성 탭 결정
  const activeTab = location.pathname === '/settings/camera' ? 'camera' : 'store';

  // 선택된 점포 ID
  const { selectedStoreId } = useSelectedStore();

  // 점포 설정 상세 조회 API (myStores도 함께 제공됨)
  const {
    data: storeSettingsData,
    isLoading: isSettingsLoading,
    refetch: refetchSettings,
  } = useGetStoreSettings(selectedStoreId);

  // 점포 설정 수정 API
  const { mutate: updateSettings, isPending: isUpdating } = useUpdateStoreSettings();

  // 점포 삭제 API
  const { mutate: deleteStoreMutate, isPending: isDeleting } = useDeleteStore();

  // storeSettings에서 myStores 추출 (최적화: 별도 API 호출 불필요)
  const stores = storeSettingsData?.myStores || [];
  const isStoresLoading = isSettingsLoading;

  // 메시지 설정
  const [greeting, setGreeting] = useState('');
  const [suspiciousMessage, setSuspiciousMessage] = useState('');
  const [longStayMessage, setLongStayMessage] = useState('');

  // TTS 상태
  const [isTtsLoading, setIsTtsLoading] = useState(false);
  const [ttsUrls, setTtsUrls] = useState({
    greetingVoiceUrl: null,
    suspiciousVoiceUrl: null,
    longTermStayVoiceUrl: null,
  });
  const ttsPollingRef = useRef(null); // TTS 폴링 타이머 참조

  // TTS 폴링 함수 (분리)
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

  // 토글 설정
  const [isCallEnabled, setIsCallEnabled] = useState(false);
  const [isAlarmEnabled, setIsAlarmEnabled] = useState(true);

  // 시간 설정
  const [callStartTime, setCallStartTime] = useState('09:00');
  const [callEndTime, setCallEndTime] = useState('22:00');

  // 점포 변경 시 localStorage에서 시간 설정 로드
  useEffect(() => {
    if (selectedStoreId) {
      const storedStartTime = localStorage.getItem(`store_${selectedStoreId}_callStartTime`);
      const storedEndTime = localStorage.getItem(`store_${selectedStoreId}_callEndTime`);
      if (storedStartTime) setCallStartTime(storedStartTime);
      if (storedEndTime) setCallEndTime(storedEndTime);
    }
  }, [selectedStoreId]);

  // 유효한 시간 형식(HH:mm)인지 검증
  const isValidTimeFormat = (time) => {
    if (!time || typeof time !== 'string') return false;
    const timeRegex = /^([01]\d|2[0-3]):([0-5]\d)$/;
    return timeRegex.test(time) && time !== '00:00';
  };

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

  // 카메라 목록 조회 API
  const { data: cameras, isLoading: isCamerasLoading, refetch: refetchCameras } = useGetCameraList(selectedStoreId);

  // 카메라 탭 선택 (cameraId 기반)
  const [activeCameraId, setActiveCameraId] = useState(null);

  // 첫 번째 카메라 자동 선택
  useEffect(() => {
    if (cameras?.length > 0 && !activeCameraId) {
      setActiveCameraId(cameras[0].cameraId);
    }
  }, [cameras, activeCameraId]);

  // 카메라 이름 변경 모달
  const [isModalOpen, setIsModalOpen] = useState(false);
  const [editingCameraId, setEditingCameraId] = useState(null);

  // 카메라 등록 모달
  const [isCameraRegisterModalOpen, setIsCameraRegisterModalOpen] = useState(false);

  // 점포 등록 모달
  const [isStoreModalOpen, setIsStoreModalOpen] = useState(false);

  const tabs = [
    { id: 'store', label: '일반' },
    { id: 'camera', label: '카메라' },
  ];

  const handleDeleteStore = (storeId) => {
    if (window.confirm('정말 삭제하시겠습니까?')) {
      deleteStoreMutate(storeId, {
        onSuccess: () => {
          alert('점포가 삭제되었습니다.');
          refetchSettings();
        },
        onError: (error) => {
          alert('점포 삭제에 실패했습니다.');
          console.error('점포 삭제 실패:', error);
        },
      });
    }
  };

  const handleSave = () => {
    if (!selectedStoreId) {
      alert('점포를 선택해주세요.');
      return;
    }

    // 수정된 설정 데이터 (API 명세서 필드명에 맞춤)
    // 백엔드에서 name, location을 필수로 요구함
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

          // TTS 폴링 시작 (분리된 함수 호출)
          startTtsPolling();
        },
        onError: (error) => {
          alert('설정 수정에 실패했습니다.');
          console.error('설정 수정 실패:', error);
        },
      }
    );
  };

  const handleEditCameraName = (cameraId) => {
    setEditingCameraId(cameraId);
    setIsModalOpen(true);
  };

  const handleSaveCameraName = async (newName) => {
    try {
      const result = await updateCameraName(editingCameraId, newName);

      alert(result.message || '카메라 이름이 수정되었습니다.');

      await refetchCameras();
    } catch (error) {
      const errorMsg = error.response?.data?.message || '카메라 이름 수정에 실패했습니다.';
      alert(errorMsg);
      throw error;
    }
  };

  const handleStoreRegistrationSuccess = (data) => {
    // 점포 등록 성공 시 설정 새로고침 (myStores 포함)
    console.log('점포 등록 성공:', data);
    refetchSettings();
  };

  // 카메라 등록 핸들러
  const handleCreateCamera = async (cameraData) => {
    if (!selectedStoreId) {
      alert('점포를 선택해주세요.');
      return;
    }

    try {
      const result = await createCamera({
        storeId: selectedStoreId,
        ...cameraData,
      });

      alert(result.message || '카메라가 등록되었습니다.');
      await refetchCameras();
      setIsCameraRegisterModalOpen(false);
    } catch (error) {
      const errorMsg = error.response?.data?.message || '카메라 등록에 실패했습니다.';
      alert(errorMsg);
      console.error('카메라 등록 실패:', error);
    }
  };

  // 카메라 삭제 핸들러
  const handleDeleteCamera = async (cameraId) => {
    if (!window.confirm('정말 삭제하시겠습니까?')) {
      return;
    }

    try {
      const result = await deleteCamera(cameraId);
      alert(result.message || '카메라가 삭제되었습니다.');

      const { data: updatedCameras } = await refetchCameras();

      // 삭제된 카메라가 현재 선택된 카메라인 경우 첫 번째 카메라 자동 선택
      if (activeCameraId === cameraId) {
        if (updatedCameras?.length > 0) {
          setActiveCameraId(updatedCameras[0].cameraId);
        } else {
          setActiveCameraId(null);
        }
      }
    } catch (error) {
      const errorMsg = error.response?.data?.message || '카메라 삭제에 실패했습니다.';
      alert(errorMsg);
      console.error('카메라 삭제 실패:', error);
    }
  };

  // 현재 선택된 카메라
  const activeCamera = cameras?.find((camera) => camera.cameraId === activeCameraId);

  return (
    <div className="settings-page">
      <Header />
      <Sidebar />

      <main className="settings-content">
        <div className="settings-container">
          {/* 서브 탭 네비게이션 */}
          <nav className="settings-tabs">
            {tabs.map((tab) => (
              <button
                key={tab.id}
                className={`settings-tab ${activeTab === tab.id ? 'active' : ''}`}
                onClick={() => navigate(tab.id === 'camera' ? '/settings/camera' : '/settings/general')}
              >
                {tab.label}
              </button>
            ))}
          </nav>

          {/* 탭 컨텐츠 */}
          <div className="settings-tab-content">
            {activeTab === 'store' && (
              <div className="tab-panel">
                {/* 점포 관리 섹션 */}
                <section className="settings-section">
                  <h2 className="section-title">점포</h2>
                  <div className="store-cards">
                    {isStoresLoading ? (
                      <span>로딩 중...</span>
                    ) : (
                      <>
                        {stores.map((store) => (
                          <StoreCard
                            key={store.storeId}
                            name={store.name}
                            address={store.location}
                            onDelete={() => handleDeleteStore(store.storeId)}
                          />
                        ))}
                        <button className="store-add-btn" onClick={() => setIsStoreModalOpen(true)}>
                          +
                        </button>
                      </>
                    )}
                  </div>
                </section>

                {/* 메시지 설정 섹션 */}
                <section className="settings-section">
                  <h2 className="section-title">메시지 설정</h2>
                  <div className="message-settings">
                    <MessageInput
                      label="인사"
                      value={greeting}
                      onChange={setGreeting}
                      placeholder="어서오세요 고객님!"
                      isLoading={isTtsLoading}
                      audioUrl={ttsUrls.greetingVoiceUrl}
                    />
                    <MessageInput
                      label="이상 행동"
                      value={suspiciousMessage}
                      onChange={setSuspiciousMessage}
                      placeholder="이상 행동 감지 시 표시할 메시지"
                      isLoading={isTtsLoading}
                      audioUrl={ttsUrls.suspiciousVoiceUrl}
                    />
                    <MessageInput
                      label="장기 체류"
                      value={longStayMessage}
                      onChange={setLongStayMessage}
                      placeholder="장기 체류 감지 시 표시할 메시지"
                      isLoading={isTtsLoading}
                      audioUrl={ttsUrls.longTermStayVoiceUrl}
                    />
                  </div>
                </section>

                {/* 고객 호출 설정 */}
                <section className="settings-section">
                  <div className="toggle-row">
                    <ToggleSwitch
                      label="고객 호출 활성화"
                      checked={isCallEnabled}
                      onChange={setIsCallEnabled}
                    />
                    {isCallEnabled && (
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

                {/* 실시간 알림 설정 */}
                <section className="settings-section">
                  <ToggleSwitch
                    label="실시간 알림 발송"
                    checked={isAlarmEnabled}
                    onChange={setIsAlarmEnabled}
                  />
                  <p className="settings-description">
                    절도 의심 이벤트 발생 시 실시간으로 알림을 받습니다.
                  </p>
                </section>

                {/* 수정하기 버튼 */}
                <div className="settings-actions">
                  <button className="btn-save" onClick={handleSave} disabled={isUpdating}>
                    {isUpdating ? '수정 중...' : '수정하기'}
                  </button>
                </div>
              </div>
            )}

            {activeTab === 'camera' && (
              <div className="tab-panel">
                {/* 카메라 관리 섹션 */}
                <section className="settings-section">
                  <div className="camera-tab-list">
                    {isCamerasLoading ? (
                      <span className="no-camera-message">로딩 중...</span>
                    ) : (
                      <>
                        {cameras?.map((camera) => (
                          <CameraTab
                            key={camera.cameraId}
                            label={camera.customName}
                            isActive={activeCameraId === camera.cameraId}
                            onClick={() => setActiveCameraId(camera.cameraId)}
                            showEditButton={true}
                            onEditClick={() => handleEditCameraName(camera.cameraId)}
                          />
                        ))}
                        <button
                          className="camera-add-btn"
                          onClick={() => setIsCameraRegisterModalOpen(true)}
                        >
                          +
                        </button>
                      </>
                    )}
                  </div>
                  <div className="camera-preview">
                    {activeCamera ? (
                      <>
                        <CameraCard
                          name={activeCamera.customName}
                          status={activeCamera.roleDescription}
                          isOnline={true}
                        />
                        <button
                          className="btn-delete-camera"
                          onClick={() => handleDeleteCamera(activeCamera.cameraId)}
                        >
                          카메라 삭제
                        </button>
                      </>
                    ) : (
                      <div className="no-camera-preview">
                        카메라를 선택해주세요
                      </div>
                    )}
                  </div>
                </section>

                {/* 카메라 이름 변경 모달 */}
                <CameraNameEditModal
                  isOpen={isModalOpen}
                  onClose={() => setIsModalOpen(false)}
                  currentName={
                    cameras?.find((camera) => camera.cameraId === editingCameraId)?.customName || ''
                  }
                  onSave={handleSaveCameraName}
                />

                {/* 카메라 등록 모달 */}
                <CameraRegistrationModal
                  isOpen={isCameraRegisterModalOpen}
                  onClose={() => setIsCameraRegisterModalOpen(false)}
                  onSave={handleCreateCamera}
                />
              </div>
            )}
          </div>
        </div>

        {/* 점포 등록 모달 */}
        <StoreRegistrationModal
          isOpen={isStoreModalOpen}
          onClose={() => setIsStoreModalOpen(false)}
          onSuccess={handleStoreRegistrationSuccess}
        />
      </main>
    </div>
  );
}

export default SettingsPage;
