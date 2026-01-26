import './RecordCard.css'

function RecordCard({ record, onClick }) {
  return (
    <div
      className="record-card"
      onClick={onClick}
      style={{ cursor: onClick ? 'pointer' : 'default' }}
    >
      <div className="record-card-date">{record.date}</div>
      <div className="record-card-time">{record.timeRange}</div>
      <div className={`record-card-type record-card-type--${record.type}`}>
        {record.title}
      </div>
      {record.categoryLabels && record.categoryLabels.length > 1 && (
        <div className="record-card-categories">
          {record.categoryLabels.slice(1).map((label, idx) => (
            <span key={idx} className="record-card-category-tag">+{label}</span>
          ))}
        </div>
      )}
      <div className="record-card-duration">
        <i className="fa-regular fa-clock"></i>
        <span>{record.duration}</span>
      </div>
    </div>
  )
}

export default RecordCard
