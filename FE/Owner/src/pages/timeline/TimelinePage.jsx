import { useMemo, useEffect, useRef, useCallback } from 'react'
import Header from '@/widgets/header/ui/Header'
import Sidebar from '@/widgets/sidebar/ui/Sidebar'
import { TimelineBlock } from '@/widgets/timeline-block'
import { FilterButtons } from '@/shared/ui'
import { formatDateDisplay } from '@/shared/lib'
import {
  useTimelineStats,
  useTimelineList,
  useTimelineFilterStore,
  mapTimelineEventToUI,
  mapTimelineStatsToFilters,
  typeToApiType,
} from '@/features/timeline'
import { useSelectedStore } from '@/features/store'
import './TimelinePage.css'

function TimelinePage() {
  // 선택된 점포 ID
  const { selectedStoreId } = useSelectedStore()

  // Zustand store
  const { activeFilter, setActiveFilter, resetFilter } = useTimelineFilterStore()

  // Timeline 진입 시 필터 초기화
  useEffect(() => {
    resetFilter()
  }, [resetFilter])

  // 오늘 날짜 포맷 (표시용)
  const todayDisplay = useMemo(() => formatDateDisplay(), [])

  // API: 통계 조회 (필터 버튼 count용) - 날짜 파라미터 없음
  const { data: statsData, isLoading: statsLoading } = useTimelineStats(selectedStoreId)

  // API: 타임라인 리스트 조회 - 날짜 파라미터 없음
  const {
    data: eventsData,
    isLoading: eventsLoading,
    fetchNextPage,
    hasNextPage,
    isFetchingNextPage,
  } = useTimelineList(selectedStoreId, {
    type: typeToApiType[activeFilter],
  })

  // 필터 버튼 데이터 (타임라인에서는 '일반' 제외)
  const filters = useMemo(() => {
    if (!statsData) {
      return [
        { id: 'all', label: '전체', count: 0 },
        { id: 'theft', label: '절도 의심', count: 0 },
        { id: 'mismatch', label: '미결제 의심', count: 0 },
      ]
    }
    return mapTimelineStatsToFilters(statsData.stats, statsData.totalCount)
  }, [statsData])

  // 이벤트 리스트 (모든 페이지 합치기 + UI 형식으로 변환, 장기체류 제외)
  const events = useMemo(() => {
    if (!eventsData) return []
    return eventsData.pages.flatMap((page) =>
      page.events
        .filter((event) => event.category !== 'LONGTERM')
        .map(mapTimelineEventToUI)
    )
  }, [eventsData])

  // 로딩 상태
  const isLoading = statsLoading || eventsLoading

  // 무한 스크롤: Intersection Observer
  const observerRef = useRef(null)
  const listRef = useRef(null)
  const lastElementRef = useCallback(
    (node) => {
      if (isFetchingNextPage) return
      if (observerRef.current) observerRef.current.disconnect()

      observerRef.current = new IntersectionObserver(
        (entries) => {
          if (entries[0].isIntersecting && hasNextPage) {
            fetchNextPage()
          }
        },
        {
          root: listRef.current,
          rootMargin: '100px',
        }
      )

      if (node) observerRef.current.observe(node)
    },
    [isFetchingNextPage, hasNextPage, fetchNextPage]
  )

  return (
    <div className="timeline-page">
      <Header />
      <Sidebar />

      <main className="timeline-content">
        <FilterButtons
          filters={filters}
          activeFilter={activeFilter}
          onFilterChange={setActiveFilter}
        />

        <div className="timeline-date">{todayDisplay}</div>

        <div className="timeline-list" ref={listRef}>
          {isLoading ? (
            <div className="timeline-loading">로딩 중...</div>
          ) : events.length === 0 ? (
            <div className="timeline-empty">오늘 발생한 사건이 없습니다.</div>
          ) : (
            <>
              {events.map((event) => (
                <TimelineBlock key={event.id} event={event} />
              ))}
              {/* 무한 스크롤 감지 요소 */}
              <div ref={lastElementRef} className="timeline-scroll-trigger" />
              {isFetchingNextPage && (
                <div className="timeline-loading">로딩 중...</div>
              )}
            </>
          )}
        </div>
      </main>
    </div>
  )
}

export default TimelinePage
