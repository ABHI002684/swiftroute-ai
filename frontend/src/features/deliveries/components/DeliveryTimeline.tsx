
import { useEffect, useState } from 'react'
import { CheckCircle2, Circle, Clock, Package } from 'lucide-react'

import { getDeliveryHistory } from '../services/deliveryService'
import type { DeliveryEvent } from '../types/delivery'

interface Props {
  deliveryId: number
}

function DeliveryTimeline({ deliveryId }: Props) {
  const [events, setEvents] = useState<DeliveryEvent[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    let active = true

    getDeliveryHistory(deliveryId)
      .then((data) => {
        if (active) setEvents(data)
      })
      .catch(() => {
        if (active) {
          setError('Unable to load delivery history.')
        }
      })
      .finally(() => {
        if (active) setLoading(false)
      })

    return () => {
      active = false
    }
  }, [deliveryId])

  const formatDate = (value: string) =>
    new Date(value).toLocaleString('en-IN', {
      day: '2-digit',
      month: 'short',
      year: 'numeric',
      hour: '2-digit',
      minute: '2-digit',
    })

  if (loading) {
    return (
      <div className="delivery-timeline-message">
        <Clock size={17} />
        Loading delivery history...
      </div>
    )
  }

  if (error) {
    return <div className="delivery-form-error">{error}</div>
  }

  if (events.length === 0) {
    return (
      <div className="delivery-timeline-message">
        No activity history available for this delivery.
      </div>
    )
  }

  return (
    <section className="delivery-timeline-section">
      <h3>Delivery activity</h3>

      <div className="delivery-timeline">
        {events.map((event, index) => {
          const isLatest = index === events.length - 1

          return (
            <div className="delivery-timeline-item" key={event.id}>
              <div className="delivery-timeline-marker">
                {isLatest ? (
                  <CheckCircle2 size={19} />
                ) : (
                  <Circle size={19} />
                )}
              </div>

              <div className="delivery-timeline-content">
                <div className="delivery-timeline-title">
                  <Package size={15} />
                  <strong>{event.description}</strong>
                </div>

                <span className="delivery-timeline-date">
                  {formatDate(event.created_at)}
                </span>

                {(event.old_status || event.new_status) && (
                  <p className="delivery-timeline-status">
                    {event.old_status
                      ? event.old_status.replaceAll('_', ' ')
                      : 'Initial'}
                    {' → '}
                    {event.new_status?.replaceAll('_', ' ') ?? '—'}
                  </p>
                )}

                {event.employee_name && (
                  <p className="delivery-timeline-employee">
                    Employee: {event.employee_name}
                  </p>
                )}
              </div>
            </div>
          )
        })}
      </div>
    </section>
  )
}

export default DeliveryTimeline
