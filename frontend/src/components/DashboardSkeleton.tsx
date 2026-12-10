
export default function DashboardSkeleton() {

  return (

    <div
      className="dashboard-loading"
      role="status"
    >

      <span className="muted">
        Loading business report...
      </span>

      <div
        className="metrics"
        aria-hidden="true"
      >

        {[0, 1, 2, 3].map(index => (

          <div
            className="metric"
            key={index}
          >

            <div className="skeleton skeleton-label" />

            <div className="skeleton skeleton-value" />

          </div>

        ))}

      </div>


      <div
        className="panel"
        aria-hidden="true"
      >

        <div className="skeleton skeleton-heading" />

        {[85, 60, 45, 30, 70].map(width => (

          <div
            key={width}
            className="skeleton skeleton-row"
            style={{
              width: `${width}%`
            }}
          />

        ))}

      </div>

    </div>

  )
}
