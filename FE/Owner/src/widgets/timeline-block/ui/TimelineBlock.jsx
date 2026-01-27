import { useNavigate } from 'react-router-dom'
import { EventCard } from '@/shared/ui'
import './TimelineBlock.css'

function TimelineBlock({ event }) {
  const navigate = useNavigate()

  const getTimeIndicatorClass = (score) => {
    if (score >= 80) return 'danger'
    if (score >= 40) return 'warning'
    return 'normal'
  }

  const handleClick = () => {
    navigate(`/video-viewer/${event.id}`, { state: { event } })
  }

  return (
    <div className="timeline-item">
      <div className="timeline-time-section">
        <span
          className={`time-indicator ${getTimeIndicatorClass(event.score)}`}
        ></span>
        <span className="time-text">{event.time}</span>
      </div>

      <EventCard event={event} onClick={handleClick} />
    </div>
  )
}

export default TimelineBlock
