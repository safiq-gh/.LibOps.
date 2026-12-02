import { useEffect, useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import apiClient from '../api/client';
import Navbar from '../components/Navbar';
import BorrowNotifications from '../components/BorrowNotifications';
import type { User } from '../types/user';

export default function Books() {
  const [user, setUser] = useState<User | null>(null);
  const [books, setBooks] = useState<any[]>([]);
  const [borrows, setBorrows] = useState<any[]>([]);
  const navigate = useNavigate();

  useEffect(() => {
    apiClient.get('/users/me')
      .then(res => {
        setUser(res.data);
        return Promise.all([apiClient.get('/books/'), apiClient.get('/borrow/me')]);
      })
      .then(([booksRes, borrowRes]) => {
        setBooks(booksRes.data);
        setBorrows(borrowRes.data);
      })
      .catch(() => navigate('/login'));
  }, [navigate]);

  const activeBorrowByBookId = new Map(
    borrows.filter(r => r.status === 'borrowed').map(r => [r.book_id, r])
  );

  const handleBorrowAndRead = async (bookId: string) => {
    try {
      await apiClient.post('/borrow/', { book_id: bookId });
      navigate(`/books/${bookId}/read`);
    } catch (err: any) {
      alert(err.response?.data?.detail || 'Failed to borrow book');
    }
  };

  if (!user) return <p className="text-center mt-16 text-secondary italic">Loading...</p>;

  return (
    <div>
      <Navbar user={user} />
      <main className="container">
        <BorrowNotifications records={borrows} />
        <div className="flex justify-between items-center mb-12">
          <h1 className="mb-0">Library Catalog</h1>
        </div>
        
        {books.length === 0 ? (
          <p className="text-secondary italic">The collection is currently empty.</p>
        ) : (
          <div className="grid-container" id="books-grid">
            {books.map(book => {
              const activeBorrow = activeBorrowByBookId.get(book.id);
              return (
                <div key={book.id} className="book-card" id={`book-${book.id}`}>
                  {book.cover_image_url ? (
                    <img 
                      src={book.cover_image_url} 
                      alt={book.title} 
                      className="book-cover"
                    />
                  ) : (
                    <div className="book-cover">
                      No Cover Image
                    </div>
                  )}
                  
                  <div className="flex flex-col flex-1">
                    <h3 className="font-semibold text-primary mb-1">{book.title}</h3>
                    <p className="text-secondary text-sm mb-4">by {book.author}</p>
                    
                    <div className="mt-auto pt-4 border-t border-border-light">
                      <p className="text-xs text-tertiary mb-4">
                        ISBN: {book.isbn} &middot; {book.available_copies} of {book.total_copies} available
                      </p>
                      
                      {activeBorrow ? (
                        <Link
                          to={`/books/${book.id}/read`}
                          className="btn w-full text-center block"
                          id={`btn-read-${book.id}`}
                        >
                          Read Now
                        </Link>
                      ) : (
                        <button 
                          className="btn w-full" 
                          disabled={book.available_copies <= 0}
                          onClick={() => handleBorrowAndRead(book.id)}
                          id={`btn-borrow-${book.id}`}
                        >
                          {book.available_copies > 0 ? 'Borrow & Read' : 'Currently Unavailable'}
                        </button>
                      )}
                    </div>
                  </div>
                </div>
              );
            })}
          </div>
        )}
      </main>
    </div>
  );
}
