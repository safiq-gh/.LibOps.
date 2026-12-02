import { useEffect, useState } from 'react';
import { Link, useNavigate, useParams } from 'react-router-dom';
import apiClient from '../api/client';
import Navbar from '../components/Navbar';
import type { User } from '../types/user';

type ReaderTheme = 'paper' | 'sepia' | 'night';

const THEME_STYLES: Record<ReaderTheme, { background: string; color: string; borderColor: string }> = {
  paper: { background: '#ffffff', color: '#1a1a1a', borderColor: '#e5e5e5' },
  sepia: { background: '#f5efe0', color: '#3b2f1e', borderColor: '#dfd3ba' },
  night: { background: '#17191e', color: '#e6e8ec', borderColor: '#2d313b' },
};

export default function ReadBook() {
  const { bookId } = useParams<{ bookId: string }>();
  const [user, setUser] = useState<User | null>(null);
  const [book, setBook] = useState<any | null>(null);
  const [error, setError] = useState('');
  const [fontSize, setFontSize] = useState(18);
  const [theme, setTheme] = useState<ReaderTheme>('sepia');
  const navigate = useNavigate();

  useEffect(() => {
    apiClient
      .get('/users/me')
      .then((res) => {
        setUser(res.data);
        return apiClient.get(`/books/${bookId}/read`);
      })
      .then((res) => setBook(res.data))
      .catch((err: any) => {
        if (err.response?.status === 401) {
          navigate('/login');
          return;
        }
        setError(err.response?.data?.detail || 'Unable to open book in Reading Mode.');
      });
  }, [bookId, navigate]);

  const handleReturn = async () => {
    if (!book?.record_id) return;
    try {
      await apiClient.post(`/borrow/${book.record_id}/return`);
      alert('Book returned successfully!');
      navigate('/history');
    } catch (err: any) {
      alert(err.response?.data?.detail || 'Failed to return book');
    }
  };

  if (!user && !error) {
    return <p className="text-center mt-16 text-secondary italic">Loading...</p>;
  }

  return (
    <div>
      {user && <Navbar user={user} />}
      <main className="container" style={{ maxWidth: '860px' }}>
        {error ? (
          <div className="auth-panel mt-12" style={{ maxWidth: '560px', marginInline: 'auto' }}>
            <h2 className="mb-4">Reading Mode Unavailable</h2>
            <p className="alert alert-danger mb-6">{error}</p>
            <div className="flex gap-4">
              <Link to="/books" className="btn">
                Back to Catalog
              </Link>
              <Link to="/history" className="btn btn-text">
                Reading History
              </Link>
            </div>
          </div>
        ) : !book ? (
          <p className="text-center mt-16 text-secondary italic">Opening book...</p>
        ) : (
          <div>
            <div className="flex flex-wrap justify-between items-center gap-4 mb-6">
              <Link to="/books" className="text-sm text-secondary">
                &larr; Back to Catalog
              </Link>

              <div className="flex flex-wrap items-center gap-3">
                <button
                  type="button"
                  className="btn btn-sm"
                  onClick={() => setFontSize((s) => Math.max(14, s - 2))}
                >
                  A-
                </button>
                <button
                  type="button"
                  className="btn btn-sm"
                  onClick={() => setFontSize((s) => Math.min(26, s + 2))}
                >
                  A+
                </button>
                {(['paper', 'sepia', 'night'] as ReaderTheme[]).map((mode) => (
                  <button
                    key={mode}
                    type="button"
                    className="btn btn-sm"
                    style={{
                      opacity: theme === mode ? 1 : 0.6,
                      textTransform: 'capitalize',
                    }}
                    onClick={() => setTheme(mode)}
                  >
                    {mode}
                  </button>
                ))}
                <button type="button" className="btn btn-sm" onClick={handleReturn}>
                  Return Book
                </button>
              </div>
            </div>

            {book.notification_status === 'overdue' && (
              <div className="alert alert-danger mb-6">
                <strong>Return Overdue:</strong> Due on {new Date(book.due_date).toLocaleDateString()}.
                Return within the {book.grace_period_days}-day grace period to avoid automatic revocation.
              </div>
            )}
            {book.notification_status === 'due_soon' && (
              <div className="alert mb-6" style={{ border: '1px solid var(--border-dark)' }}>
                <strong>Due Soon:</strong> {book.days_remaining} day(s) remaining (due{' '}
                {new Date(book.due_date).toLocaleDateString()}).
              </div>
            )}

            <article
              style={{
                ...THEME_STYLES[theme],
                border: `1px solid ${THEME_STYLES[theme].borderColor}`,
                borderRadius: '8px',
                padding: '2.5rem',
                lineHeight: 1.8,
                fontSize: `${fontSize}px`,
                boxShadow: '0 8px 24px rgba(0,0,0,0.06)',
              }}
            >
              <header className="flex items-center gap-6 mb-8 pb-6" style={{ borderBottom: `1px solid ${THEME_STYLES[theme].borderColor}` }}>
                {book.cover_image_url && (
                  <img
                    src={book.cover_image_url}
                    alt={book.title}
                    style={{ width: '72px', height: '104px', objectFit: 'cover', borderRadius: '4px' }}
                  />
                )}
                <div>
                  <h1 className="mb-1" style={{ color: THEME_STYLES[theme].color, fontSize: '1.75rem' }}>
                    {book.title}
                  </h1>
                  <p style={{ opacity: 0.78, fontSize: '0.95rem' }}>
                    by {book.author} &middot; Due {new Date(book.due_date).toLocaleDateString()}
                  </p>
                </div>
              </header>

              <div style={{ whiteSpace: 'pre-wrap' }}>
                {book.content ||
                  'No reading text has been added to this book yet. Ask an administrator to add reading content from the Librarian Desk.'}
              </div>
            </article>
          </div>
        )}
      </main>
    </div>
  );
}
