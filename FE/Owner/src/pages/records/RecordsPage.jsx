import { useMemo, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import DatePicker from 'react-datepicker'
import 'react-datepicker/dist/react-datepicker.css'
import Header from '@/widgets/header/ui/Header'
import Sidebar from '@/widgets/sidebar/ui/Sidebar'
import { FilterButtons } from '@/shared/ui'
import RecordCard from './RecordCard'
import { formatDateToApi, getToday, getDaysAgo } from '@/shared/lib'
import {
  useEventStats,
  useEventList,
  useEventFilterStore,
  mapEventToUI,
  mapStatsToFilters,
  typeToApiType,
} from '@/features/event'
import { useSelectedStore } from '@/features/store'
import './RecordsPage.css'

function RecordsPage() {
  const navigate = useNavigate()

  // 선택된 점포 ID
  const { selectedStoreId } = useSelectedStore()

  // Zustand store
  const { activeFilter, startDate, endDate, setActiveFilter, setDateRange } = useEventFilterStore()

  // Records 진입 시 기본 일주일 범위로 초기화
  useEffect(() => {
    setDateRange(getDaysAgo(7), getToday())
  }, [setDateRange])

  // DatePicker용 Date 객체 변환
  const datePickerStart = startDate ? new Date(startDate) : null
  const datePickerEnd = endDate ? new Date(endDate) : null

  // DatePicker 변경 핸들러
  const handleDateChange = (range) => {
    const [start, end] = range
    setDateRange(
      start ? formatDateToApi(start) : null,
      end ? formatDateToApi(end) : null
    )
  }

  // API: 통계 조회 (필터 버튼 count용)
  const { data: statsData, isLoading: statsLoading } = useEventStats(selectedStoreId, {
    startDate,
    endDate,
  })

  // API: 이벤트 리스트 조회
  const {
    data: eventsData,
    isLoading: eventsLoading,
    fetchNextPage,
    hasNextPage,
    isFetchingNextPage,
  } = useEventList(selectedStoreId, {
    type: typeToApiType[activeFilter],
    startDate,
    endDate,
  })

  // 필터 버튼 데이터 (영상 기록에서는 '일반' 항상 포함)
  const filters = useMemo(() => {
    if (!statsData) {
      return [
        { id: 'all', label: '전체', count: 0 },
        { id: 'theft', label: '절도 의심', count: 0 },
        { id: 'mismatch', label: '미결제 의심', count: 0 },
        { id: 'longstay', label: '장기체류', count: 0 },
        { id: 'normal', label: '일반', count: 0 },
      ]
    }
    const result = mapStatsToFilters(statsData.stats, statsData.totalCount)
    // 백엔드에서 NORMAL 통계가 안 오더라도 '일반' 버튼 항상 표시
    if (!result.find((f) => f.id === 'normal')) {
      result.push({ id: 'normal', label: '일반', count: 0 })
    }
    return result
  }, [statsData])

  // 이벤트 리스트 (모든 페이지 합치기 + UI 형식으로 변환)
  const events = useMemo(() => {
    if (!eventsData) return []
    return eventsData.pages.flatMap((page) =>
      page.events.map(mapEventToUI)
    )
  }, [eventsData])

  // 로딩 상태
  const isLoading = statsLoading || eventsLoading

  return (
    <div className="records-page">
      <Header />
      <Sidebar />

      <main className="records-content">
        <div className="records-controls">
          <FilterButtons
            filters={filters}
            activeFilter={activeFilter}
            onFilterChange={setActiveFilter}
          />

          <div className="records-date-range">
            <DatePicker
              selectsRange
              startDate={datePickerStart}
              endDate={datePickerEnd}
              onChange={handleDateChange}
              dateFormat="yyyy. M. d"
              placeholderText="날짜 선택"
              className="records-date-picker-input"
              calendarClassName="records-date-picker-calendar"
              popperClassName="records-date-picker-popper"
              showPopperArrow={false}
            />
          </div>
        </div>

        <div className="records-list">
          {isLoading ? (
            <div className="records-loading">로딩 중...</div>
          ) : events.length === 0 ? (
            <div className="records-empty">해당 기간에 발생한 사건이 없습니다.</div>
          ) : (
            <>
              {events.map((event) => (
                <RecordCard
                  key={event.id}
                  event={event}
                  onClick={() => navigate(`/video-viewer/${event.id}`)}
                />
              ))}
              {hasNextPage && (
                <button
                  className="records-load-more"
                  onClick={() => fetchNextPage()}
                  disabled={isFetchingNextPage}
                >
                  {isFetchingNextPage ? '로딩 중...' : '더 보기'}
                </button>
              )}
            </>
          )}
        </div>
      </main>
    </div>
  )
}

export default RecordsPage
