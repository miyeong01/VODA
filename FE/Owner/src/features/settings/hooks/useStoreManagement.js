import { useState } from 'react';
import { useDeleteStore } from '@/features/store';

/**
 * 점포 관리 상태 및 삭제 로직을 담당하는 커스텀 훅
 * @param {Function} refetchSettings - 점포 설정 새로고침 함수
 * @returns {Object} 점포 관련 상태 및 함수들
 */
export const useStoreManagement = (refetchSettings) => {
    // 점포 삭제 API
    const { mutate: deleteStoreMutate, isPending: isDeleting } = useDeleteStore();

    // 점포 등록 모달
    const [isStoreModalOpen, setIsStoreModalOpen] = useState(false);

    // 점포 삭제 확인 모달
    const [isDeleteModalOpen, setIsDeleteModalOpen] = useState(false);
    const [deleteTargetStoreId, setDeleteTargetStoreId] = useState(null);

    // 점포 삭제 버튼 클릭 핸들러 (모달 열기)
    const handleDeleteStore = (storeId) => {
        setDeleteTargetStoreId(storeId);
        setIsDeleteModalOpen(true);
    };

    // 점포 삭제 확인 핸들러
    const handleConfirmDelete = () => {
        if (deleteTargetStoreId) {
            deleteStoreMutate(deleteTargetStoreId, {
                onSuccess: () => {
                    setIsDeleteModalOpen(false);
                    setDeleteTargetStoreId(null);
                    refetchSettings();
                },
                onError: (error) => {
                    alert('점포 삭제에 실패했습니다.');
                    console.error('점포 삭제 실패:', error);
                },
            });
        }
    };

    // 삭제 모달 닫기 핸들러
    const handleCloseDeleteModal = () => {
        setIsDeleteModalOpen(false);
        setDeleteTargetStoreId(null);
    };

    // 점포 등록 성공 핸들러
    const handleStoreRegistrationSuccess = (data) => {
        console.log('점포 등록 성공:', data);
        refetchSettings();
    };

    return {
        // 점포 삭제
        handleDeleteStore,
        isDeleting,
        // 점포 삭제 확인 모달
        isDeleteModalOpen,
        handleConfirmDelete,
        handleCloseDeleteModal,
        // 점포 등록 모달
        isStoreModalOpen,
        setIsStoreModalOpen,
        handleStoreRegistrationSuccess,
    };
};
