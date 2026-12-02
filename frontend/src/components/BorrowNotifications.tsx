import { Link } from 'react-router-dom';

interface BorrowNotificationsProps {
  records: any[];
}

export default function BorrowNotifications({ records }: Readonly<BorrowNotificationsProps>) {
  const alerts = records.filter((r) =>
    ['due_soon', 'overdue', 'revoked'].includes(r.notification_status)
  );

  if (alerts.length === 0) return null;

  return (
    <div className="flex flex-col gap-3 mb-8" id="borrow-notifications">
      {alerts.map((record) => {
        const dueLabel = new Date(record.due_date).toLocaleDateString();
        if (record.notification_status === 'overdue') {
          return (
            <div key={record.id} className="alert alert-danger flex justify-between items-center gap-4">
              <span>
                <strong>Overdue:</strong> &ldquo;{record.book.title}&rdquo; was due on {dueLabel}.
                Return it before the 3-day grace period ends or access will be automatically revoked.
              </span>
              <Link to={`/books/${record.book.id}/read`} className="btn btn-sm">
                Read / Return
              </Link>
            </div>
          );
        }
        if (record.notification_status === 'due_soon') {
          return (
            <div key={record.id} className="alert flex justify-between items-center gap-4" style={{ border: '1px solid var(--border-dark)' }}>
              <span>
                <strong>Due Soon:</strong> &ldquo;{record.book.title}&rdquo; is due in {record.days_remaining} day(s) ({dueLabel}).
              </span>
              <Link to={`/books/${record.book.id}/read`} className="btn btn-sm">
                Open Reader
              </Link>
            </div>
          );
        }
        return (
          <div key={record.id} className="alert alert-danger flex justify-between items-center gap-4">
            <span>
              <strong>Auto-Revoked:</strong> Your access to &ldquo;{record.book.title}&rdquo; was automatically revoked after passing the return grace period.
            </span>
            <Link to="/books" className="btn btn-sm">
              Borrow Again
            </Link>
          </div>
        );
      })}
    </div>
  );
}
