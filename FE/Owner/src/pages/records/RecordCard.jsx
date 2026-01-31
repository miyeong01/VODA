import './RecordCard.css'

const categoryToClassName = {
  '절도 의심': 'theft',
  '미결제 의심': 'mismatch',
  '일반': 'normal',
}

function RecordCard({ record, onClick }) {
  return (
    <div
      className="record-card"
      onClick={onClick}
      style={{ cursor: onClick ? 'pointer' : 'default' }}
    >
      <div className="record-card-date">{record.date}</div>
      <div className="record-card-time">{record.timeRange}</div>
      <div className="record-card-type">
        {record.categoryLabels ? (
          record.categoryLabels.map((label, idx) => (
            <span key={idx}>
              {idx > 0 && <span className="record-card-separator">  </span>}
              <span className={`record-card-label--${categoryToClassName[label] || 'normal'}`}>
                {label}
              </span>
            </span>
          ))
        ) : (
          <span className={`record-card-label--${record.type}`}>{record.title}</span>
        )}
      </div>
      <div className="record-card-duration">
        <i className="fa-regular fa-clock"></i>
        <span>{record.duration}</span>
      </div>
    </div>
  )
}

export default RecordCard
