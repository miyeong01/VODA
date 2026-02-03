import { useRef, useEffect, useCallback } from 'react';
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
  useSettingsForm,
  useTtsPolling,
  useCameraManagement,
  useStoreManagement,
} from '@/features/settings';
import {
  StoreRegistrationModal,
  useGetStoreSettings,
  useGetStores,
  useSelectedStore,
} from '@/features/store';
import { useVideoStream } from '@/features/video-stream';
import { useCurrentStore } from '@/features/store';
import { CameraTab, CameraCard, ConfirmModal } from '@/shared/ui';
import './SettingsPage.css';


// VideoElement 컴포넌트 (대시보드와 동일)
function VideoElement({ streamManager }) {
  const videoRef = useRef(null);

  useEffect(() => {
    if (streamManager && videoRef.current) {
      streamManager.addVideoElement(videoRef.current);
    }
  }, [streamManager]);

  return (
    <video
      ref={videoRef}
      autoPlay
      playsInline
      muted
      style={{ width: '100%', height: '100%', objectFit: 'cover' }}
    />
  );
}

function SettingsPage() {
  const location = useLocation();
  const navigate = useNavigate();

  // URL 경로에 따라 활성 탭 결정
  const activeTab = location.pathname === '/settings/camera' ? 'camera' : 'store';

  // 선택된 점포 ID
  const { selectedStoreId } = useSelectedStore();

  // 점포 설정 상세 조회 API
  const {
    data: storeSettingsData,
    isLoading: isSettingsLoading,
    refetch: refetchSettings,
  } = useGetStoreSettings(selectedStoreId);

  // 점포 목록 조회 API (sessionId 포함)
  const { data: stores = [], isLoading: isStoresLoading, refetch: refetchStores } = useGetStores();

  // TTS 폴링 훅
  const { isTtsLoading, ttsUrls, startTtsPolling } = useTtsPolling(selectedStoreId);

  // 점포 설정 폼 훅
  const {
    greeting,
    setGreeting,
    suspiciousMessage,
    setSuspiciousMessage,
    isCallEnabled,
    setIsCallEnabled,
    isAlarmEnabled,
    setIsAlarmEnabled,
    callStartTime,
    setCallStartTime,
    callEndTime,
    setCallEndTime,
    handleSave,
    isUpdating,
  } = useSettingsForm(selectedStoreId, storeSettingsData, startTtsPolling);

  // 카메라 관리 훅
  const {
    cameras,
    isCamerasLoading,
    activeCameraId,
    setActiveCameraId,
    activeCamera,
    isModalOpen,
    setIsModalOpen,
    editingCameraId,
    handleEditCameraName,
    handleSaveCameraName,
    isCameraRegisterModalOpen,
    setIsCameraRegisterModalOpen,
    handleCreateCamera,
    handleDeleteCamera,
  } = useCameraManagement(selectedStoreId);

  // 점포 관리 훅
  const handleRefetch = () => {
    refetchSettings();
    refetchStores();
  };
  const {
    handleDeleteStore,
    isDeleting,
    isDeleteModalOpen,
    handleConfirmDelete,
    handleCloseDeleteModal,
    isStoreModalOpen,
    setIsStoreModalOpen,
    handleStoreRegistrationSuccess,
  } = useStoreManagement(handleRefetch);

  // 현재 점포 및 비디오 스트리밍
  const { currentStore } = useCurrentStore();
  const { subscribers, isConnected } = useVideoStream(currentStore?.sessionId);

  // 카메라 스트림 매칭
  const findMatchingStream = useCallback((camera) => {
    if (!camera) return null;
    return subscribers.find((sub) => sub.name === camera.role);
  }, [subscribers]);

  const tabs = [
    { id: 'store', label: '일반' },
    { id: 'camera', label: '카메라' },
  ];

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
                            cameraCount={store.cameraCount}
                            sessionId={store.sessionId}
                            isSelected={store.storeId === selectedStoreId}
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

                  </div>
                </section>

                {/* 고객 호출 설정 */}
                <section className="settings-section">
                  <div className="customer-call-section">
                    <div className="customer-call-header">
                      <div>
                        <h3 className="customer-call-title">고객 호출 활성화</h3>
                        <p className="settings-description">
                          활성화된 시간대에 키오스크를 통해 고객이 점주에게 통화를 요청할 수 있습니다.
                        </p>
                      </div>
                      <ToggleSwitch
                        label=""
                        checked={isCallEnabled}
                        onChange={setIsCallEnabled}
                      />
                    </div>
                    {isCallEnabled && (
                      <div className="customer-call-time">
                        <TimeSelector
                          label="활성화 시간"
                          startTime={callStartTime}
                          endTime={callEndTime}
                          onStartChange={setCallStartTime}
                          onEndChange={setCallEndTime}
                        />
                      </div>
                    )}
                  </div>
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
                        {(() => {
                          const stream = findMatchingStream(activeCamera);
                          const hasStream = !!stream;
                          return (
                            <>
                              <CameraCard
                                name={activeCamera.customName}
                                status={hasStream ? '수신 중' : '대기 중'}
                                isOnline={hasStream}
                              >
                                {hasStream ? (
                                  <VideoElement streamManager={stream.streamManager} />
                                ) : (
                                  <div className="stream-placeholder">
                                    <span>{isConnected ? '📹 스트림 대기 중...' : '🔄 서버 연결 중...'}</span>
                                  </div>
                                )}
                              </CameraCard>
                              <button
                                className="btn-delete-camera"
                                onClick={() => handleDeleteCamera(activeCamera.cameraId)}
                              >
                                카메라 삭제
                              </button>
                            </>
                          );
                        })()}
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

        {/* 점포 삭제 확인 모달 */}
        <ConfirmModal
          isOpen={isDeleteModalOpen}
          onClose={handleCloseDeleteModal}
          onConfirm={handleConfirmDelete}
          title="점포 삭제"
          message={<>정말 이 점포를 삭제하시겠습니까?<br />삭제된 점포는 복구할 수 없습니다.</>}
          confirmText="삭제"
          cancelText="취소"
          isLoading={isDeleting}
        />
      </main>
    </div>
  );
}

export default SettingsPage;
