import './RecordCard.css'

function RecordCard({ event, onClick }) {
  return (
    <div
      className="record-card"
      onClick={onClick}
      style={{ cursor: onClick ? 'pointer' : 'default' }}
    >
      <div className="record-card-date">{event.date}</div>
      <div className="record-card-time">{event.timeRange}</div>
      <div className={`record-card-type record-card-type--${event.type}`}>
        {event.title}
      </div>
      <div className="record-card-duration">
        <i className="fa-regular fa-clock"></i>
        <span>{event.duration}</span>
      </div>
    </div>
  )
}

export default RecordCard
