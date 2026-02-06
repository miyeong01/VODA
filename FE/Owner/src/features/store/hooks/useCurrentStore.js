import { useMemo, useEffect } from 'react';
import { useGetStores } from './useGetStores';
import { useSelectedStore } from '../model/useSelectedStore';

/**
 * 현재 선택된 점포 정보를 반환하는 커스텀 훅
 * - useSelectedStore (Zustand)와 useGetStores (TanStack Query) 조합
 * - sessionId 포함한 전체 store 정보 반환
 * @returns {Object} { currentStore, setCurrentStoreId, stores, isLoading }
 */
export const useCurrentStore = () => {
  const { data: stores, isLoading, error } = useGetStores();
  const { selectedStoreId, setSelectedStore } = useSelectedStore();

  // stores 로드 후 선택된 게 없으면 첫 번째 store 자동 선택
  useEffect(() => {
    if (stores && stores.length > 0 && !selectedStoreId) {
      setSelectedStore(stores[0].storeId);
    }
  }, [stores, selectedStoreId, setSelectedStore]);

  const currentStore = useMemo(() => {
    if (!stores || stores.length === 0) return null;

    // 선택된 store 찾기
    const found = stores.find((s) => s.storeId === selectedStoreId);
    return found || stores[0];
  }, [stores, selectedStoreId]);

  return {
    currentStore,                    // { storeId, sessionId, name, location, cameraCount }
    setCurrentStoreId: setSelectedStore,  // (storeId) => void
    stores,                          // 전체 점포 목록
    isLoading,
    error,
  };
};
