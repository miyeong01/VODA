import { useState, useEffect } from 'react';
import { useGetCameraList } from '@/features/camera';
import { updateCameraName, createCamera, deleteCamera } from '@/features/camera/api/cameraApi';

/**
 * 카메라 관리 상태 및 CRUD 로직을 담당하는 커스텀 훅
 * @param {number} selectedStoreId - 선택된 점포 ID
 * @returns {Object} 카메라 관련 상태 및 함수들
 */
export const useCameraManagement = (selectedStoreId) => {
    // 카메라 목록 조회 API
    const { data: cameras, isLoading: isCamerasLoading, refetch: refetchCameras } = useGetCameraList(selectedStoreId);

    // 카메라 탭 선택 (cameraId 기반)
    const [activeCameraId, setActiveCameraId] = useState(null);

    // 카메라 이름 변경 모달
    const [isModalOpen, setIsModalOpen] = useState(false);
    const [editingCameraId, setEditingCameraId] = useState(null);

    // 카메라 등록 모달
    const [isCameraRegisterModalOpen, setIsCameraRegisterModalOpen] = useState(false);

    // 첫 번째 카메라 자동 선택
    useEffect(() => {
        if (cameras?.length > 0 && !activeCameraId) {
            setActiveCameraId(cameras[0].cameraId);
        }
    }, [cameras, activeCameraId]);

    // 현재 선택된 카메라
    const activeCamera = cameras?.find((camera) => camera.cameraId === activeCameraId);

    // 카메라 이름 변경 핸들러
    const handleEditCameraName = (cameraId) => {
        setEditingCameraId(cameraId);
        setIsModalOpen(true);
    };

    // 카메라 이름 저장 핸들러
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

    return {
        // 카메라 목록 및 상태
        cameras,
        isCamerasLoading,
        activeCameraId,
        setActiveCameraId,
        activeCamera,
        // 카메라 이름 변경 모달
        isModalOpen,
        setIsModalOpen,
        editingCameraId,
        handleEditCameraName,
        handleSaveCameraName,
        // 카메라 등록 모달
        isCameraRegisterModalOpen,
        setIsCameraRegisterModalOpen,
        handleCreateCamera,
        // 카메라 삭제
        handleDeleteCamera,
    };
};
