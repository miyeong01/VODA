import './EventCard.css'

function EventCard({ event, showDate = false, onClick }) {
  return (
    <div className="event-card" onClick={onClick} style={{ cursor: onClick ? 'pointer' : 'default' }}>
      <div className="event-card-thumbnail">
        {event.thumbnail ? (
          <img src={event.thumbnail} alt="썸네일" />
        ) : (
          <div className="event-card-thumbnail-placeholder"></div>
        )}
      </div>

      <div className="event-card-content">
        <div className="event-card-header">
          <span className={`event-card-title event-card-title--${event.type}`}>{event.title}</span>
          {event.score != null && (
            <>
              <span className="event-card-separator">|</span>
              <span className="event-card-score">점수 {event.score}</span>
            </>
          )}
        </div>
        <div className="event-card-ai-note">
          {event.aiMessage}
        </div>
        {showDate && event.date && (
          <div className="event-card-date">{event.date}</div>
        )}
      </div>

      <div className="event-card-duration">
        <i className="fa-regular fa-clock"></i>
        <span>{event.duration}</span>
      </div>
    </div>
  )
}

export default EventCard
