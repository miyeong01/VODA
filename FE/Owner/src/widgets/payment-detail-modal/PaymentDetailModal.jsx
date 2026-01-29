import { useState, useEffect } from 'react'
import { getMismatchDetail } from '@/features/event'
import './PaymentDetailModal.css'


function PaymentDetailModal({ isOpen, onClose, eventId }) {
  const [items, setItems] = useState([])
  const [message, setMessage] = useState('')
  const [isLoading, setIsLoading] = useState(false)
  const [error, setError] = useState(null)

  useEffect(() => {
    if (isOpen && eventId) {
      fetchMismatchDetail()
    }
  }, [isOpen, eventId])

  const fetchMismatchDetail = async () => {
    setIsLoading(true)
    setError(null)
    try {
      const response = await getMismatchDetail(eventId)
      setItems(response.data?.items || [])
      setMessage(response.message || '')
    } catch (err) {
      setError('품목 대조 정보를 불러올 수 없습니다.')
      console.error('Failed to fetch mismatch detail:', err)
    } finally {
      setIsLoading(false)
    }
  }

  if (!isOpen) return null

  const mismatchCount = items.filter(item => item.isMismatch).length

  return (
    <div className="payment-detail-overlay" onClick={onClose}>
      <div className="payment-detail-modal" onClick={(e) => e.stopPropagation()}>
        {/* 경고 메시지 */}
        <div className="payment-detail-warning">
          <i className="fa-solid fa-circle-exclamation"></i>
          <span>{message || 'AI 감지 목록과 고객 결제 목록이 일치하지 않습니다.'}</span>
        </div>

        {/* 불일치 배지 */}
        {mismatchCount > 0 && (
          <div className="payment-detail-mismatch-section">
            <div className="payment-detail-mismatch-badge">
              불일치 {mismatchCount}
            </div>
          </div>
        )}

        {/* 품목 테이블 */}
        <div className="payment-detail-table-container">
          {isLoading ? (
            <div className="payment-detail-loading">로딩 중...</div>
          ) : error ? (
            <div className="payment-detail-error">{error}</div>
          ) : (
            <table className="payment-detail-table">
              <thead>
                <tr>
                  <th className="th-image"></th>
                  <th className="th-name"></th>
                  <th>결제 수량</th>
                  <th>AI 감지 수량</th>
                </tr>
              </thead>
              <tbody>
                {items.map((item, index) => (
                  <tr key={index}>
                    <td className="item-image-cell">
                      <div className="item-image-placeholder">
                        {/* TODO: 상품 이미지 URL 연결 */}
                      </div>
                    </td>
                    <td className={`item-name ${item.isMismatch ? 'mismatch-text' : ''}`}>
                      {item.name}
                    </td>
                    <td className={item.isMismatch ? 'mismatch-text' : ''}>
                      {item.count}
                    </td>
                    <td className={item.isMismatch ? 'mismatch-text' : ''}>
                      {item.aiCount}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </div>

        {/* 안내 문구 */}
        <p className="payment-detail-notice">
          영상을 통해 한 번 더 확인해 주세요.
        </p>

        {/* 확인 버튼 */}
        <button className="payment-detail-confirm-btn" onClick={onClose}>
          확인
        </button>
      </div>
    </div>
  )
}

export default PaymentDetailModal
