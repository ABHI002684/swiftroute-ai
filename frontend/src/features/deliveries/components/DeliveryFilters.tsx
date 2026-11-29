
import type {
  DeliveryFilters as Filters,
  DeliveryPriority,
  DeliveryStatus,
} from '../types/delivery'

interface Props {
  filters: Filters
  onChange: (filters: Filters) => void
}

function DeliveryFilters({ filters, onChange }: Props) {
  return (
    <div className="delivery-filters">
      <input
        type="search"
        placeholder="Filter loaded tracking numbers..."
        value={filters.city === undefined ? '' : undefined}
        disabled
        aria-label="Tracking number search is not supported by the current backend"
      />

      <select
        value={filters.city ?? ''}
        onChange={(event) =>
          onChange({
            ...filters,
            city: event.target.value || undefined,
            skip: 0,
          })
        }
      >
        <option value="">All cities</option>
        <option value="Delhi">Delhi</option>
        <option value="Mumbai">Mumbai</option>
        <option value="Bengaluru">Bengaluru</option>
      </select>

      <select
        value={filters.status ?? ''}
        onChange={(event) =>
          onChange({
            ...filters,
            status: (event.target.value || undefined) as
              | DeliveryStatus
              | undefined,
            skip: 0,
          })
        }
      >
        <option value="">All statuses</option>
        <option value="pending">Pending</option>
        <option value="assigned">Assigned</option>
        <option value="picked_up">Picked up</option>
        <option value="in_transit">In transit</option>
        <option value="delivered">Delivered</option>
        <option value="delayed">Delayed</option>
        <option value="failed">Failed</option>
        <option value="cancelled">Cancelled</option>
      </select>

      <select
        value={filters.priority ?? ''}
        onChange={(event) =>
          onChange({
            ...filters,
            priority: (event.target.value || undefined) as
              | DeliveryPriority
              | undefined,
            skip: 0,
          })
        }
      >
        <option value="">All priorities</option>
        <option value="low">Low</option>
        <option value="normal">Normal</option>
        <option value="high">High</option>
        <option value="urgent">Urgent</option>
      </select>
    </div>
  )
}

export default DeliveryFilters
