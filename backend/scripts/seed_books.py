"""Idempotent seed script to populate LibOps with 10 classic public-domain books."""

import argparse
from typing import TypedDict

import app.models  # noqa: F401 - register all SQLAlchemy models
from app.crud import crud_book
from app.db.session import SessionLocal
from app.schemas.book import BookCreate


class SeedBookData(TypedDict):
    isbn: str
    title: str
    author: str
    publisher: str
    category: str
    description: str
    published_year: int
    total_copies: int
    content: str


BOOKS: list[SeedBookData] = [
    {
        "isbn": "978-0-14-143951-8",
        "title": "Pride and Prejudice",
        "author": "Jane Austen",
        "publisher": "Penguin Classics",
        "category": "Classic Fiction",
        "description": "A witty portrait of manners, marriage, and misunderstandings in Regency England.",
        "published_year": 1813,
        "total_copies": 4,
        "content": (
            "Chapter 1\n\n"
            "It is a truth universally acknowledged, that a single man in possession of a good fortune, "
            "must be in want of a wife.\n\n"
            "However little known the feelings or views of such a man may be on his first entering a "
            "neighbourhood, this truth is so well fixed in the minds of the surrounding families, that he "
            "is considered the rightful property of some one or other of their daughters.\n\n"
            "\"My dear Mr. Bennet,\" said his lady to him one day, \"have you heard that Netherfield Park "
            "is let at last?\"\n\n"
            "Mr. Bennet replied that he had not.\n\n"
            "\"But it is,\" returned she; \"for Mrs. Long has just been here, and she told me all about it.\"\n\n"
            "Mr. Bennet made no answer.\n\n"
            "\"Do you not want to know who has taken it?\" cried his wife impatiently.\n\n"
            "\"You want to tell me, and I have no objection to hearing it.\"\n\n"
            "This was invitation enough. \"Why, my dear, you must know, Mrs. Long says that Netherfield "
            "is taken by a young man of large fortune from the north of England; that he came down on "
            "Monday in a chaise and four to see the place, and was so much delighted with it, that he "
            "agreed with Mr. Morris immediately; that he is to take possession before Michaelmas, and "
            "some of his servants are to be in the house by the end of next week.\""
        ),
    },
    {
        "isbn": "978-0-14-143947-1",
        "title": "Frankenstein",
        "author": "Mary Shelley",
        "publisher": "Penguin Classics",
        "category": "Gothic Science Fiction",
        "description": "Victor Frankenstein's ambition to create life unleashes a tragic reckoning.",
        "published_year": 1818,
        "total_copies": 3,
        "content": (
            "Letter 1 — To Mrs. Saville, England (St. Petersburgh, Dec. 11th, 17—)\n\n"
            "You will rejoice to hear that no disaster has accompanied the commencement of an enterprise "
            "which you have regarded with such evil forebodings. I arrived here yesterday, and my first task "
            "is to assure my dear sister of my welfare and increasing confidence in the success of my undertaking.\n\n"
            "I am already far north of London, and as I walk in the streets of Petersburgh, I feel a cold "
            "northern breeze play upon my cheeks, which braces my nerves and fills me with delight. Do you "
            "understand this feeling? This breeze, which has travelled from the regions towards which I am "
            "advancing, gives me a foretaste of those icy climes.\n\n"
            "Chapter 4\n\n"
            "No one can conceive the variety of feelings which bore me onwards, like a hurricane, in the first "
            "enthusiasm of success. Life and death appeared to me ideal bounds, which I should first break "
            "through, and pour a torrent of light into our dark world. A new species would bless me as its "
            "creator and source; many happy and excellent natures would owe their being to me."
        ),
    },
    {
        "isbn": "978-0-14-143976-1",
        "title": "Alice's Adventures in Wonderland",
        "author": "Lewis Carroll",
        "publisher": "Macmillan Collectors Library",
        "category": "Fantasy",
        "description": "Alice tumbles down a rabbit hole into a surreal world of logic puzzles and wonder.",
        "published_year": 1865,
        "total_copies": 5,
        "content": (
            "Chapter I — Down the Rabbit-Hole\n\n"
            "Alice was beginning to get very tired of sitting by her sister on the bank, and of having "
            "nothing to do: once or twice she had peeped into the book her sister was reading, but it had "
            "no pictures or conversations in it, \"and what is the use of a book,\" thought Alice, "
            "\"without pictures or conversations?\"\n\n"
            "So she was considering in her own mind (as well as she could, for the hot day made her feel "
            "very sleepy and stupid), whether the pleasure of making a daisy-chain would be worth the trouble "
            "of getting up and picking the daisies, when suddenly a White Rabbit with pink eyes ran close by her.\n\n"
            "There was nothing so very remarkable in that; nor did Alice think it so very much out of the "
            "way to hear the Rabbit say to itself, \"Oh dear! Oh dear! I shall be late!\" (when she thought "
            "it over afterwards, it occurred to her that she ought to have wondered at this, but at the time "
            "it all seemed quite natural); but when the Rabbit actually took a watch out of its waistcoat-pocket, "
            "and looked at it, and then hurried on, Alice started to her feet, for it flashed across her mind "
            "that she had never before seen a rabbit with either a waistcoat-pocket, or a watch to take out of it."
        ),
    },
    {
        "isbn": "978-0-14-043771-3",
        "title": "The Adventures of Sherlock Holmes",
        "author": "Arthur Conan Doyle",
        "publisher": "George Newnes",
        "category": "Mystery",
        "description": "Twelve classic detective cases solved by Sherlock Holmes and Dr. John Watson.",
        "published_year": 1892,
        "total_copies": 3,
        "content": (
            "I. A Scandal in Bohemia\n\n"
            "To Sherlock Holmes she is always the woman. I have seldom heard him mention her under any other "
            "name. In his eyes she eclipses and predominates the whole of her sex. It was not that he felt "
            "any emotion akin to love for Irene Adler. All emotions, and that one particularly, were abhorrent "
            "to his cold, precise but admirably balanced mind.\n\n"
            "One night—it was on the twentieth of March, 1888—I was returning from a journey to a patient "
            "(for I had now returned to civil practice), when my way led me through Baker Street. As I passed "
            "the well-remembered door, which must always be associated in my mind with my wooing, and with the "
            "dark incidents of the Study in Scarlet, I was seized with a keen desire to see Holmes again, and "
            "to know how he was employing his extraordinary powers.\n\n"
            "\"You see, but you do not observe. The distinction is clear. For example, you have frequently seen "
            "the steps which lead up from the hall to this room. How often?\" \"Well, some hundreds of times.\" "
            "\"Then how many are there?\" \"How many? I don't know.\" \"Quite so! You have not observed. "
            "And yet you have seen. That is just my point. Now, I know that there are seventeen steps, because "
            "I have both seen and observed.\""
        ),
    },
    {
        "isbn": "978-0-14-143997-6",
        "title": "The Time Machine",
        "author": "H. G. Wells",
        "publisher": "William Heinemann",
        "category": "Science Fiction",
        "description": "A Victorian inventor travels hundreds of thousands of years into humanity's future.",
        "published_year": 1895,
        "total_copies": 3,
        "content": (
            "Chapter I — Introduction\n\n"
            "The Time Traveller (for so it will be convenient to speak of him) was expounding a recondite "
            "matter to us. His grey eyes shone and twinkled, and his usually pale face was flushed and animated. "
            "The fire burned brightly, and the soft radiance of the incandescent lights in the lilies of silver "
            "caught the bubbles that flashed and passed in our glasses.\n\n"
            "\"You must follow me carefully. I shall have to controvert one or two ideas that are almost "
            "universally accepted. The geometry, for instance, they taught you at school is founded on a "
            "misconception.\"\n\n"
            "\"Is not that rather a large thing to expect us to begin upon?\" said Filby, an argumentative person "
            "with red hair.\n\n"
            "\"Clearly,\" the Time Traveller proceeded, \"any real body must have extension in four directions: "
            "it must have Length, Breadth, Thickness, and—Duration. There are really four dimensions, three which "
            "we call the three planes of Space, and a fourth, Time.\""
        ),
    },
    {
        "isbn": "978-0-14-143984-6",
        "title": "Dracula",
        "author": "Bram Stoker",
        "publisher": "Archibald Constable and Company",
        "category": "Gothic Horror",
        "description": "Jonathan Harker's journey to Transylvania reveals an ancient immortal threat.",
        "published_year": 1897,
        "total_copies": 2,
        "content": (
            "Chapter I — Jonathan Harker's Journal (Kept in shorthand)\n\n"
            "3 May. Bistritz.—Left Munich at 8:35 P.M., on 1st May, arriving at Vienna early next morning; "
            "should have arrived at 6:46, but train was an hour late. Buda-Pesth seems a wonderful place, "
            "from the glimpse which I got of it from the train and the little I could walk through the streets.\n\n"
            "I feared to go very far from the station, as we had arrived late and would start as near the "
            "correct time as possible. The impression I had was that we were leaving the West and entering "
            "the East; the most western of splendid bridges over the Danube, which is here of noble width and "
            "depth, took us among the traditions of Turkish rule.\n\n"
            "4 May.—I found that my landlord had got a letter from the Count, directing him to secure the best "
            "place on the coach for me; but on making inquiries as to details he seemed somewhat reticent, "
            "and pretended that he could not understand my German."
        ),
    },
    {
        "isbn": "978-0-14-243724-7",
        "title": "Moby-Dick",
        "author": "Herman Melville",
        "publisher": "Harper & Brothers",
        "category": "Adventure",
        "description": "Ishmael sails aboard the Pequod under Captain Ahab's obsessive pursuit of the white whale.",
        "published_year": 1851,
        "total_copies": 2,
        "content": (
            "Chapter 1 — Loomings\n\n"
            "Call me Ishmael. Some years ago—never mind how long precisely—having little or no money in my "
            "purse, and nothing particular to interest me on shore, I thought I would sail about a little and "
            "see the watery part of the world. It is a way I have of driving off the spleen and regulating the "
            "circulation.\n\n"
            "Whenever I find myself growing grim about the mouth; whenever it is a damp, drizzly November in "
            "my soul; whenever I find myself involuntarily pausing before coffin warehouses, and bringing up "
            "the rear of every funeral I meet; and especially whenever my hypos get such an upper hand of me, "
            "that it requires a strong moral principle to prevent me from deliberately stepping into the street, "
            "and methodically knocking people's hats off—then, I account it high time to get to sea as soon as I can.\n\n"
            "There now is your insular city of the Manhattoes, belted round by wharves as Indian isles by coral "
            "reefs—commerce surrounds it with her surf. Right and left, the streets take you waterward."
        ),
    },
    {
        "isbn": "978-0-7432-7356-5",
        "title": "The Great Gatsby",
        "author": "F. Scott Fitzgerald",
        "publisher": "Charles Scribner's Sons",
        "category": "Literary Fiction",
        "description": "Nick Carraway observes the glittering illusions and tragedy of Jay Gatsby on Long Island.",
        "published_year": 1925,
        "total_copies": 4,
        "content": (
            "Chapter 1\n\n"
            "In my younger and more vulnerable years my father gave me some advice that I've been turning "
            "over in my mind ever since.\n\n"
            "\"Whenever you feel like criticizing any one,\" he told me, \"just remember that all the people "
            "in this world haven't had the advantages that you've had.\"\n\n"
            "He didn't say any more, but we've always been unusually communicative in a reserved way, and I "
            "understood that he meant a great deal more than that. In consequence, I'm inclined to reserve all "
            "judgments, a habit that has opened up many curious natures to me and also made me the victim of "
            "not a few veteran bores.\n\n"
            "Only Gatsby, the man who gives his name to this book, was exempt from my reaction—Gatsby, who "
            "represented everything for which I have an unaffected scorn. If personality is an unbroken series "
            "of successful gestures, then there was something gorgeous about him, some heightened sensitivity "
            "to the promises of life."
        ),
    },
    {
        "isbn": "978-1-59030-225-5",
        "title": "The Art of War",
        "author": "Sun Tzu (Translated by Lionel Giles)",
        "publisher": "Luzac & Co.",
        "category": "Strategy",
        "description": "An ancient treatise on strategy, preparation, adaptability, and knowing yourself and your rival.",
        "published_year": 1910,
        "total_copies": 3,
        "content": (
            "Chapter I — Laying Plans\n\n"
            "Sun Tzu said: The art of war is of vital importance to the State. It is a matter of life and death, "
            "a road either to safety or to ruin. Hence it is a subject of inquiry which can on no account be neglected.\n\n"
            "The art of war, then, is governed by five constant factors, to be taken into account in one's "
            "deliberations, when seeking to determine the conditions obtaining in the field:\n"
            "(1) The Moral Law; (2) Heaven; (3) Earth; (4) The Commander; (5) Method and discipline.\n\n"
            "Chapter III — Attack by Stratagem\n\n"
            "Hence the saying: If you know the enemy and know yourself, you need not fear the result of a hundred "
            "battles. If you know yourself but not the enemy, for every victory gained you will also suffer a "
            "defeat. If you know neither the enemy nor yourself, you will succumb in every battle."
        ),
    },
    {
        "isbn": "978-0-14-044933-4",
        "title": "Meditations",
        "author": "Marcus Aurelius (Translated by George Long)",
        "publisher": "George Bell & Sons",
        "category": "Philosophy",
        "description": "Private Stoic reflections on duty, equanimity, resilience, and self-mastery.",
        "published_year": 180,
        "total_copies": 4,
        "content": (
            "Book II\n\n"
            "Begin the morning by saying to thyself, I shall meet with the busy-body, the ungrateful, arrogant, "
            "deceitful, envious, unsocial. All these things happen to them by reason of their ignorance of what is "
            "good and evil.\n\n"
            "Every moment think steadily as a Roman and a man to do what thou hast in hand with perfect and "
            "simple dignity, and feeling of affection, and freedom, and justice; and to give thyself relief from "
            "all other thoughts.\n\n"
            "Book IV\n\n"
            "You have power over your mind—not outside events. Realize this, and you will find strength.\n\n"
            "Waste no more time arguing about what a good man should be. Be one."
        ),
    },
]


def seed_books(*, update_existing: bool = False) -> tuple[int, int, int]:
    """Insert 10 classic books idempotently by ISBN. Returns (created, updated, skipped)."""
    db = SessionLocal()
    created = 0
    updated = 0
    skipped = 0
    try:
        for item in BOOKS:
            existing = crud_book.get_by_isbn(db, isbn=item["isbn"])
            if existing:
                if update_existing:
                    crud_book.update(db, db_obj=existing, obj_in=dict(item))
                    updated += 1
                else:
                    skipped += 1
                continue

            book_in = BookCreate(
                isbn=item["isbn"],
                title=item["title"],
                author=item["author"],
                publisher=item["publisher"],
                category=item["category"],
                description=item["description"],
                content=item["content"],
                published_year=item["published_year"],
                total_copies=item["total_copies"],
                available_copies=item["total_copies"],
            )
            crud_book.create(db, obj_in=book_in)
            created += 1
    finally:
        db.close()

    return created, updated, skipped


def main() -> None:
    parser = argparse.ArgumentParser(description="Seed LibOps with 10 real classic books.")
    parser.add_argument(
        "--update",
        action="store_true",
        help="Update metadata/content for matching ISBNs without overwriting cover images.",
    )
    args = parser.parse_args()
    created, updated, skipped = seed_books(update_existing=args.update)
    print(f"Seed complete: created={created}, updated={updated}, skipped={skipped} (total catalogued={len(BOOKS)})")


if __name__ == "__main__":
    main()
