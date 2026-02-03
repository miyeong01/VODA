import { useMemo, useEffect, useRef, useCallback } from 'react'
import { useNavigate } from 'react-router-dom'
import DatePicker from 'react-datepicker'
import { ko } from 'date-fns/locale'
import 'react-datepicker/dist/react-datepicker.css'
import Header from '@/widgets/header/ui/Header'
import Sidebar from '@/widgets/sidebar/ui/Sidebar'
import { FilterButtons } from '@/shared/ui'
import RecordCard from './RecordCard'
import { formatDateToApi } from '@/shared/lib'
import {
  useRecordsStats,
  useRecordsList,
  useRecordsFilterStore,
  mapRecordToUI,
  mapRecordsStatsToFilters,
  typeToApiType,
} from '@/features/records'
import { useSelectedStore } from '@/features/store'
import './RecordsPage.css'

function RecordsPage() {
  const navigate = useNavigate()

  // 선택된 점포 ID
  const { selectedStoreId } = useSelectedStore()

  // Zustand store
  const { activeFilter, startDate, endDate, setActiveFilter, setDateRange, resetToWeek } = useRecordsFilterStore()

  // Records 진입 시 기본 일주일 범위로 초기화
  useEffect(() => {
    resetToWeek()
  }, [resetToWeek])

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
  const { data: statsData, isLoading: statsLoading } = useRecordsStats(selectedStoreId, {
    startDate,
    endDate,
  })

  // API: 영상 기록 리스트 조회
  const {
    data: recordsData,
    isLoading: recordsLoading,
    fetchNextPage,
    hasNextPage,
    isFetchingNextPage,
  } = useRecordsList(selectedStoreId, {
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
        { id: 'normal', label: '일반', count: 0 },
      ]
    }
    const result = mapRecordsStatsToFilters(statsData.stats, statsData.totalCount)
    // 백엔드에서 NORMAL 통계가 안 오더라도 '일반' 버튼 항상 표시
    if (!result.find((f) => f.id === 'normal')) {
      result.push({ id: 'normal', label: '일반', count: 0 })
    }
    return result
  }, [statsData])

  // 영상 기록 리스트 (모든 페이지 합치기 + UI 형식으로 변환, 장기체류만 있는 영상 제외)
  const records = useMemo(() => {
    if (!recordsData) return []
    return recordsData.pages.flatMap((page) =>
      (page.videos || [])
        .filter((video) => {
          // categories가 LONGTERM만 있는 경우 제외
          const cats = video.categories || []
          if (cats.length === 1 && cats[0] === 'LONGTERM') return false
          return true
        })
        .map(mapRecordToUI)
    )
  }, [recordsData])

  // 로딩 상태
  const isLoading = statsLoading || recordsLoading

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
          root: listRef.current, // 스크롤 컨테이너를 root로 지정
          rootMargin: '100px', // 바닥에서 100px 전에 미리 로드
        }
      )

      if (node) observerRef.current.observe(node)
    },
    [isFetchingNextPage, hasNextPage, fetchNextPage]
  )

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
              locale={ko}
              selectsRange
              startDate={datePickerStart}
              endDate={datePickerEnd}
              onChange={handleDateChange}
              maxDate={new Date()}
              dateFormat="yyyy. M. d"
              placeholderText="날짜 선택"
              className="records-date-picker-input"
              calendarClassName="records-date-picker-calendar"
              popperClassName="records-date-picker-popper"
              showPopperArrow={false}
            />
            <i className="fa-regular fa-calendar"></i>
          </div>
        </div>

        <div className="records-list" ref={listRef}>
          {isLoading ? (
            <div className="records-loading">로딩 중...</div>
          ) : records.length === 0 ? (
            <div className="records-empty">해당 기간에 기록된 영상이 없습니다.</div>
          ) : (
            <>
              {records.map((record) => (
                <RecordCard
                  key={record.id}
                  record={record}
                  onClick={() => navigate(`/records/${record.videoId}`, { state: { record } })}
                />
              ))}
              {/* 무한 스크롤 감지 요소 */}
              <div ref={lastElementRef} className="records-scroll-trigger" />
              {isFetchingNextPage && (
                <div className="records-loading">로딩 중...</div>
              )}
            </>
          )}
        </div>
      </main>
    </div>
  )
}

export default RecordsPage
